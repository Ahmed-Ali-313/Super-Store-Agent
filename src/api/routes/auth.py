"""
Authentication routes
"""
from fastapi import APIRouter, HTTPException, status
from datetime import datetime, timedelta
from jose import JWTError, jwt
from src.auth import register_user, login_user, get_or_create_session
from src.api.schemas import (
    UserRegisterRequest, 
    UserLoginRequest, 
    AuthResponse
)

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Secret key for JWT (change this in production!)
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create JWT token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


@router.post("/register", response_model=AuthResponse)
async def register(request: UserRegisterRequest):
    """Register a new user"""
    result = register_user(request.email, request.password, request.role)
    
    if result["success"]:
        # Create JWT token
        token = create_access_token(
            data={"sub": result["email"], "user_id": result["user_id"], "role": result["role"]},
            expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        # Create initial session
        get_or_create_session(result["user_id"], result["email"], result["role"])
        
        return AuthResponse(
            success=True,
            message=result["message"],
            user_id=result["user_id"],
            email=result["email"],
            role=result["role"],
            token=token
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )


@router.post("/login", response_model=AuthResponse)
async def login(request: UserLoginRequest):
    """Login user"""
    result = login_user(request.email, request.password)
    
    if result["success"]:
        # Create JWT token
        token = create_access_token(
            data={"sub": result["email"], "user_id": result["user_id"], "role": result["role"]},
            expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        # Load or create session
        get_or_create_session(result["user_id"], result["email"], result["role"])
        
        return AuthResponse(
            success=True,
            message=result["message"],
            user_id=result["user_id"],
            email=result["email"],
            role=result["role"],
            token=token
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result["message"]
        )


@router.get("/validate")
async def validate_token(token: str):
    """Validate JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        role: str = payload.get("role")
        
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        return {
            "valid": True,
            "user_id": user_id,
            "email": email,
            "role": role
        }
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
