"""
Authentication module for user login/register and session management
"""
import hashlib
import json
from src.database import get_session
from src.models import User, UserSession


def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    """Verify if password matches the hash"""
    return hash_password(password) == password_hash


def register_user(email: str, password: str, role: str) -> dict:
    """
    Register a new user
    Args:
        email: User email
        password: User password (will be hashed)
        role: 'customer' or 'admin'
    
    Returns:
        dict with success status and message
    """
    db_session = get_session()
    try:
        # Check if user already exists
        existing_user = db_session.query(User).filter(User.email == email).first()
        if existing_user:
            return {
                "success": False,
                "message": f"User with email '{email}' already exists. Please login instead.",
                "user_id": None
            }
        
        # Create new user
        password_hash = hash_password(password)
        new_user = User(
            email=email,
            password_hash=password_hash,
            role=role
        )
        db_session.add(new_user)
        db_session.commit()
        
        return {
            "success": True,
            "message": f"Registration successful! Welcome {email} [SUCCESS]",
            "user_id": new_user.user_id,
            "email": email,
            "role": role
        }
    except Exception as e:
        db_session.rollback()
        return {
            "success": False,
            "message": f"Registration error: {str(e)}",
            "user_id": None
        }
    finally:
        db_session.close()


def login_user(email: str, password: str) -> dict:
    """
    Login a user
    Args:
        email: User email
        password: User password (will be hashed and verified)
    
    Returns:
        dict with success status, user info, and message
    """
    db_session = get_session()
    try:
        user = db_session.query(User).filter(User.email == email).first()
        
        if not user:
            return {
                "success": False,
                "message": "User not found. Please register first.",
                "user_id": None
            }
        
        if not verify_password(password, user.password_hash):
            return {
                "success": False,
                "message": "Invalid password. Please try again.",
                "user_id": None
            }
        
        return {
            "success": True,
            "message": f"Welcome back {email}! 👋",
            "user_id": user.user_id,
            "email": user.email,
            "role": user.role
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Login error: {str(e)}",
            "user_id": None
        }
    finally:
        db_session.close()


def get_or_create_session(user_id: int, email: str, role: str) -> UserSession:
    """
    Get the latest session for a user or create a new one
    Returns the most recent session for loading conversation history
    """
    db_session = get_session()
    try:
        # Get the most recent session for this user
        latest_session = db_session.query(UserSession).filter(
            UserSession.user_id == user_id
        ).order_by(UserSession.created_at.desc()).first()
        
        if latest_session:
            # Return existing session data (will be loaded into memory)
            session_data = {
                "session_id": latest_session.session_id,
                "user_id": latest_session.user_id,
                "email": latest_session.user_email,
                "role": latest_session.user_role,
                "conversation_history": latest_session.conversation_history or [],
                "actions_performed": latest_session.actions_performed or []
            }
            return session_data
        else:
            # Create new session
            new_session = UserSession(
                user_id=user_id,
                user_email=email,
                user_role=role,
                conversation_history=[],
                actions_performed=[]
            )
            db_session.add(new_session)
            db_session.commit()
            
            return {
                "session_id": new_session.session_id,
                "user_id": new_session.user_id,
                "email": new_session.user_email,
                "role": new_session.user_role,
                "conversation_history": [],
                "actions_performed": []
            }
    except Exception as e:
        print(f"Error getting/creating session: {str(e)}")
        db_session.rollback()
        return {
            "session_id": None,
            "user_id": user_id,
            "email": email,
            "role": role,
            "conversation_history": [],
            "actions_performed": []
        }
    finally:
        db_session.close()


def save_session(session_id: int, conversation_history: list, actions_performed: list = None) -> bool:
    """
    Save session data to database
    """
    db_session = get_session()
    try:
        session_record = db_session.query(UserSession).filter(
            UserSession.session_id == session_id
        ).first()
        
        if session_record:
            session_record.conversation_history = conversation_history
            if actions_performed is not None:
                session_record.actions_performed = actions_performed
            db_session.commit()
            return True
        return False
    except Exception as e:
        print(f"Error saving session: {str(e)}")
        db_session.rollback()
        return False
    finally:
        db_session.close()


def create_new_session(user_id: int, email: str, role: str) -> dict:
    """
    Create a fresh new session for the user (for starting a new conversation)
    """
    db_session = get_session()
    try:
        new_session = UserSession(
            user_id=user_id,
            user_email=email,
            user_role=role,
            conversation_history=[],
            actions_performed=[]
        )
        db_session.add(new_session)
        db_session.commit()
        
        return {
            "session_id": new_session.session_id,
            "user_id": new_session.user_id,
            "email": new_session.user_email,
            "role": new_session.user_role,
            "conversation_history": [],
            "actions_performed": []
        }
    except Exception as e:
        print(f"Error creating new session: {str(e)}")
        db_session.rollback()
        return None
    finally:
        db_session.close()
