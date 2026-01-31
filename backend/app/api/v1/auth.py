"""
Authentication Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from datetime import timedelta, datetime
import logging

from app.models.user import UserCreate, User, UserResponse
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.database import get_database
from app.core.exceptions import AuthenticationError, ValidationError
from app.core.auth import get_current_user
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """Register a new user"""
    db = get_database()
    
    # Check if username exists
    existing_user = await db.users.find_one({"username": user_data.username})
    if existing_user:
        raise ValidationError("Username already exists")
    
    # Check if email exists
    existing_email = await db.users.find_one({"email": user_data.email})
    if existing_email:
        raise ValidationError("Email already registered")
    
    # Create user
    user_dict = user_data.dict()
    user_dict["password"] = get_password_hash(user_dict.pop("password"))
    user_dict["created_at"] = datetime.utcnow()
    user_dict["updated_at"] = datetime.utcnow()
    
    result = await db.users.insert_one(user_dict)
    user_dict["_id"] = result.inserted_id
    
    logger.info(f"User registered: {user_data.username}")
    
    # Prepare response
    response_dict = {
        "id": str(user_dict["_id"]),
        "username": user_dict["username"],
        "email": user_dict["email"],
        "full_name": user_dict.get("full_name"),
        "is_active": user_dict["is_active"],
        "is_admin": user_dict["is_admin"],
        "created_at": user_dict["created_at"],
        "updated_at": user_dict["updated_at"]
    }
    
    return UserResponse(**response_dict)

@router.post("/login")
async def login(username: str, password: str):
    """Login and get access token"""
    db = get_database()
    
    # Find user
    user_data = await db.users.find_one({"username": username})
    if not user_data:
        raise AuthenticationError("Invalid username or password")
    
    # Verify password
    if not verify_password(password, user_data["password"]):
        raise AuthenticationError("Invalid username or password")
    
    # Check if user is active
    if not user_data.get("is_active", True):
        raise AuthenticationError("User account is inactive")
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user_data["_id"])},
        expires_delta=access_token_expires
    )
    
    logger.info(f"User logged in: {username}")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(**current_user.dict())

@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """Logout (token revocation would be implemented here)"""
    logger.info(f"User logged out: {current_user.username}")
    return {"message": "Logged out successfully"}

