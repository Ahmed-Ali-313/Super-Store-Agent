"""
Admin routes for inventory management.
"""

from fastapi import APIRouter, HTTPException, status, Depends, Header
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from src.database import get_db
from src.models import User, UserSession
from src.api.schemas import ResetRequest, ResetResponse, ChatMessageRequest, ChatMessageResponse
from src.agents.admin import get_admin_response
from src.config import config

router = APIRouter(prefix="/api/admin", tags=["admin"])

# JWT Configuration
SECRET_KEY = config.JWT_SECRET_KEY
ALGORITHM = config.JWT_ALGORITHM


def verify_admin(
    authorization: str = Header(None), 
    db_session: Session = Depends(get_db)
):
    """Verify that user is an admin using the JWT token"""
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
        role: str = payload.get("role")
        
        if not user_id:
             raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )

        if role != "admin":
             raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        user = db_session.query(User).filter(
            User.user_id == user_id
        ).first()
        
        if not user or user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        return user
    
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    except Exception as e:
         if isinstance(e, HTTPException):
             raise e
         raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/chat/send", response_model=ChatMessageResponse)
async def send_admin_message(
    request: ChatMessageRequest, 
    user = Depends(verify_admin),
    db_session: Session = Depends(get_db)
):
    """Send a chat message to admin agent and get AI response"""
    try:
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
        
        # Process with admin AI agent - send only last 5 messages as context (excluding current)
        history_for_context = messages[:-1]  # Exclude current message
        recent_context = history_for_context[-5:] if len(history_for_context) > 5 else history_for_context
        
        try:
            ai_response = await get_admin_response(request.message, recent_context)
        except Exception as agent_error:
            print(f"[ERROR] Admin agent failed: {str(agent_error)}")
            import traceback
            traceback.print_exc()
            # Return a user-friendly error message
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"AI agent failed to process request. Please try again or rephrase your query."
            )
        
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
        print(f"Error in send_admin_message: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Server error: {str(e)}"
        )


@router.post("/reset", response_model=ResetResponse)
async def reset_accounts(
    request: ResetRequest, 
    user = Depends(verify_admin),
    db_session: Session = Depends(get_db)
):
    """Reset user accounts and database (admin only)"""
    try:
        from src.reset_accounts import reset_database
        
        # Call the reset function with the specified option
        result = reset_database(request.reset_type)
        
        if result["success"]:
            return ResetResponse(
                success=True,
                message=result["message"],
                deleted_count=result.get("deleted_count", 0)
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["message"]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        db_session.rollback()
        print(f"Error in reset_accounts: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/new-session")
async def create_new_admin_session(
    user = Depends(verify_admin),
    db_session: Session = Depends(get_db)
):
    """Create a new admin session"""
    try:
        from src.auth import create_new_session
        
        session_data = create_new_session(
            user.user_id,
            user.email,
            user.role
        )
        
        if session_data:
            return {
                "success": True,
                "session_id": session_data["session_id"],
                "message": "New admin session created"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create session"
            )
    
    except Exception as e:
        print(f"Error in create_new_admin_session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/users")
async def get_all_users(
    user = Depends(verify_admin),
    db_session: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    users = db_session.query(User).all()
    return {
        "total": len(users),
        "users": [
            {
                "user_id": u.user_id,
                "name": u.name,
                "email": u.email if u.email else "N/A",
                "role": u.role,
                "created_at": u.created_at
            }
            for u in users
        ]
    }


@router.get("/stats")
async def get_admin_stats(
    user = Depends(verify_admin),
    db_session: Session = Depends(get_db)
):
    """Get admin statistics (admin only)"""
    total_users = db_session.query(User).count()
    customers = db_session.query(User).filter(User.role == "customer").count()
    admins = db_session.query(User).filter(User.role == "admin").count()
    total_sessions = db_session.query(UserSession).count()
    
    return {
        "total_users": total_users,
        "customers": customers,
        "admins": admins,
        "total_sessions": total_sessions
    }