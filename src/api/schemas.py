"""
Pydantic models for API requests and responses
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List


class UserRegisterRequest(BaseModel):
    """User registration request"""
    name: str
    password: str
    role: str  # 'customer' or 'admin'
    email: Optional[EmailStr] = None


class UserLoginRequest(BaseModel):
    """User login request"""
    identifier: str  # Can be name or email
    password: str


class UserResponse(BaseModel):
    """User response model"""
    user_id: int
    name: str
    email: Optional[str] = None
    role: str


class AuthResponse(BaseModel):
    """Authentication response"""
    success: bool
    message: str
    user_id: Optional[int] = None
    name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    token: Optional[str] = None


class ChatMessageRequest(BaseModel):
    """Chat message request"""
    message: str
    session_id: int


class ChatMessageResponse(BaseModel):
    """Chat message response"""
    response: str
    session_id: int


class SessionHistoryResponse(BaseModel):
    """Session history response"""
    session_id: str
    history: List[dict]


class ResetRequest(BaseModel):
    """Reset accounts request"""
    reset_type: str  # 'all', 'customers', 'admins'
    password: str  # Require password confirmation


class ResetResponse(BaseModel):
    """Reset response"""
    success: bool
    message: str
    deleted_count: int


class NewSessionRequest(BaseModel):
    """New session request"""
    user_id: int
    email: str
    role: str
