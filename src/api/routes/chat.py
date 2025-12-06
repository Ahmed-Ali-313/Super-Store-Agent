"""
Chat routes
"""
from fastapi import APIRouter, HTTPException, status, WebSocket, WebSocketDisconnect, Depends, Header
from src.database import get_session
from src.models import UserSession
from src.api.schemas import ChatMessageRequest, ChatMessageResponse, SessionHistoryResponse
from jose import JWTError, jwt
import asyncio

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Secret key for JWT (must match auth.py)
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"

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
async def send_message(request: ChatMessageRequest, user_info = Depends(extract_user_from_token)):
    """Send a chat message and get AI response"""
    try:
        db_session = get_session()
        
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
        
        # TODO: Process with AI agent and get response
        # For now, return instant placeholder response
        ai_response = "Hello! I'm the Superstore Agent. How can I help you today? (AI integration coming soon)"
        
        # Add a slight delay to simulate thinking (optional)
        await asyncio.sleep(0.5)
        
        messages.append({"role": "assistant", "content": ai_response})
        
        # Save messages
        session_record.conversation_history = messages
        db_session.commit()
        db_session.close()
        
        return ChatMessageResponse(
            response=ai_response,
            session_id=request.session_id
        )
    
    except Exception as e:
        print(f"Error in send_message: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/history/{session_id}", response_model=SessionHistoryResponse)
async def get_chat_history(session_id: str, user_info = Depends(extract_user_from_token)):
    """Get chat history for a session"""
    try:
        db_session = get_session()
        
        session_record = db_session.query(UserSession).filter(
            UserSession.session_id == session_id
        ).first()
        
        if not session_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        db_session.close()
        
        return SessionHistoryResponse(
            session_id=session_id,
            history=session_record.conversation_history or []
        )
    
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
