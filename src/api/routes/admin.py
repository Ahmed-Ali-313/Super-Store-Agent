"""
Admin routes - for admin-only operations
"""
from fastapi import APIRouter, HTTPException, status, Depends
from src.auth import login_user
from src.database import get_session
from src.models import User, UserSession
from src.api.schemas import ResetRequest, ResetResponse

router = APIRouter(prefix="/api/admin", tags=["admin"])


async def verify_admin(token: str, user_id: int):
    """Verify that user is an admin"""
    db_session = get_session()
    try:
        user = db_session.query(User).filter(
            User.user_id == user_id,
            User.role == "admin"
        ).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        return user
    finally:
        db_session.close()


@router.post("/reset", response_model=ResetResponse)
async def reset_accounts(request: ResetRequest, user_id: int, email: str):
    """Reset user accounts (admin only)"""
    
    # Verify user is admin
    await verify_admin("token", user_id)
    
    # Verify password
    result = login_user(email, request.password)
    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password"
        )
    
    db_session = get_session()
    try:
        deleted_count = 0
        
        if request.reset_type == "all":
            # Delete all sessions and users
            db_session.query(UserSession).delete()
            deleted_count = db_session.query(User).count()
            db_session.query(User).delete()
            message = f"All {deleted_count} accounts deleted"
        
        elif request.reset_type == "customers":
            # Delete only customer accounts
            customer_ids = [u.user_id for u in db_session.query(User).filter(User.role == "customer").all()]
            db_session.query(UserSession).filter(
                UserSession.user_id.in_(customer_ids)
            ).delete(synchronize_session=False)
            deleted_count = db_session.query(User).filter(User.role == "customer").delete()
            message = f"All {deleted_count} customer accounts deleted"
        
        elif request.reset_type == "admins":
            # Delete only admin accounts (except current user)
            admin_ids = [u.user_id for u in db_session.query(User).filter(
                User.role == "admin",
                User.user_id != user_id
            ).all()]
            db_session.query(UserSession).filter(
                UserSession.user_id.in_(admin_ids)
            ).delete(synchronize_session=False)
            deleted_count = db_session.query(User).filter(
                User.role == "admin",
                User.user_id != user_id
            ).delete()
            message = f"All {deleted_count} admin accounts deleted (except current user)"
        
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reset type"
            )
        
        db_session.commit()
        
        return ResetResponse(
            success=True,
            message=message,
            deleted_count=deleted_count
        )
    
    except Exception as e:
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    finally:
        db_session.close()


@router.get("/users")
async def get_all_users(user_id: int):
    """Get all users (admin only)"""
    
    # Verify user is admin
    await verify_admin("token", user_id)
    
    db_session = get_session()
    try:
        users = db_session.query(User).all()
        return {
            "total": len(users),
            "users": [
                {
                    "user_id": u.user_id,
                    "email": u.email,
                    "role": u.role,
                    "created_at": u.created_at
                }
                for u in users
            ]
        }
    finally:
        db_session.close()


@router.get("/stats")
async def get_admin_stats(user_id: int):
    """Get admin statistics (admin only)"""
    
    # Verify user is admin
    await verify_admin("token", user_id)
    
    db_session = get_session()
    try:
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
    finally:
        db_session.close()
