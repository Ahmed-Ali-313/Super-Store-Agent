"""
Chat routes for customer interactions.
"""

from fastapi import APIRouter, HTTPException, status, WebSocket, WebSocketDisconnect, Depends, Header
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from src.database import get_db
from src.models import UserSession
from src.api.schemas import ChatMessageRequest, ChatMessageResponse, SessionHistoryResponse
from src.agents.customer import get_customer_response
from src.config import config

router = APIRouter(prefix="/api/chat", tags=["chat"])

# JWT Configuration
SECRET_KEY = config.JWT_SECRET_KEY
ALGORITHM = config.JWT_ALGORITHM

# Store active WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        self.active_connections[user_id] = websocket
    
    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
    
    async def broadcast(self, user_id: int, message: str):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_text(message)


manager = ConnectionManager()


def extract_user_from_token(authorization: str = Header(None)):
    """Extract user info from JWT token"""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing"
        )
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization scheme"
            )
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        email: str = payload.get("sub")
        role: str = payload.get("role")
        
        if not user_id or not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        return {"user_id": user_id, "email": email, "role": role}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post("/send", response_model=ChatMessageResponse)
async def send_message(
    request: ChatMessageRequest, 
    user_info = Depends(extract_user_from_token),
    db_session: Session = Depends(get_db)
):
    """Send a chat message and get AI response"""
    try:
        print(f"[CHAT] Received message from user {user_info['user_id']}: {request.message[:50]}...")
        
        # Get session
        session_record = db_session.query(UserSession).filter(
            UserSession.session_id == request.session_id
        ).first()
        
        if not session_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        # Add user message
        messages = session_record.conversation_history or []
        messages.append({"role": "user", "content": request.message})
        
        # Process with AI agent - send only last 5 messages as context (excluding current)
        history_for_context = messages[:-1]  # Exclude current message
        recent_context = history_for_context[-5:] if len(history_for_context) > 5 else history_for_context
        
        print(f"[CHAT] Calling agent with {len(recent_context)} context messages...")
        ai_response = await get_customer_response(request.message, recent_context)
        print(f"[CHAT] Agent response received: {ai_response[:100]}...")
        
        messages.append({"role": "assistant", "content": ai_response})
        
        # Save messages
        session_record.conversation_history = messages
        db_session.commit()
        
        return ChatMessageResponse(
            response=ai_response,
            session_id=request.session_id
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] Error in send_message: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat error: {str(e)}"
        )


@router.get("/history/{session_id}", response_model=SessionHistoryResponse)
async def get_chat_history(
    session_id: str, 
    user_info = Depends(extract_user_from_token),
    db_session: Session = Depends(get_db)
):
    """Get chat history for a session"""
    try:
        session_record = db_session.query(UserSession).filter(
            UserSession.session_id == session_id
        ).first()
        
        if not session_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        return SessionHistoryResponse(
            session_id=session_id,
            history=session_record.conversation_history or []
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in get_chat_history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/new-session")
async def create_new_session(user_info = Depends(extract_user_from_token)):
    """Create a new chat session"""
    try:
        from src.auth import create_new_session
        
        session_data = create_new_session(
            user_info["user_id"],
            user_info["email"],
            user_info["role"]
        )
        
        if session_data:
            return {
                "success": True,
                "session_id": session_data["session_id"],
                "message": "New session created"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create session"
            )
    
    except Exception as e:
        print(f"Error in create_new_session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/sessions")
async def get_user_sessions(
    user_info = Depends(extract_user_from_token),
    db_session: Session = Depends(get_db)
):
    """Get all chat sessions for the current user"""
    try:
        sessions = db_session.query(UserSession).filter(
            UserSession.user_id == user_info["user_id"]
        ).order_by(UserSession.updated_at.desc()).all()
        
        sessions_list = []
        for session in sessions:
            # Get first user message as preview
            preview = "New Chat"
            if session.conversation_history:
                for msg in session.conversation_history:
                    if msg.get("role") == "user":
                        preview = msg.get("content", "New Chat")[:50]
                        if len(msg.get("content", "")) > 50:
                            preview += "..."
                        break
            
            sessions_list.append({
                "session_id": session.session_id,
                "preview": preview,
                "updated_at": session.updated_at.isoformat() if session.updated_at else None,
                "message_count": len(session.conversation_history) if session.conversation_history else 0
            })
        
        return {"sessions": sessions_list}
    
    except Exception as e:
        print(f"Error in get_user_sessions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/session/{session_id}")
async def delete_session(
    session_id: str,
    user_info = Depends(extract_user_from_token),
    db_session: Session = Depends(get_db)
):
    """Delete a chat session"""
    try:
        session_record = db_session.query(UserSession).filter(
            UserSession.session_id == session_id,
            UserSession.user_id == user_info["user_id"]
        ).first()
        
        if not session_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        db_session.delete(session_record)
        db_session.commit()
        
        return {
            "success": True,
            "message": "Session deleted successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in delete_session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.websocket("/ws/{user_id}/{session_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int, session_id: int):
    """WebSocket endpoint for real-time chat"""
    await manager.connect(websocket, user_id)
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            # TODO: Process with AI agent
            response = f"Echo: {data}"
            
            # Send response back
            await websocket.send_text(response)
    
    except WebSocketDisconnect:
        manager.disconnect(user_id)
    except Exception as e:
        await websocket.send_text(f"Error: {str(e)}")
        manager.disconnect(user_id)