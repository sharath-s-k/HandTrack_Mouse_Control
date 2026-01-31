"""
User Management Endpoints
"""

from fastapi import APIRouter, Depends, status
from typing import List
import logging

from app.models.user import User, UserResponse, UserUpdate
from app.core.auth import get_current_user
from app.core.database import get_database
from app.core.exceptions import NotFoundError, ValidationError
from app.core.security import get_password_hash
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: User = Depends(get_current_user)):
    """Get current user's profile"""
    return UserResponse(**current_user.dict())

@router.put("/me", response_model=UserResponse)
async def update_my_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update current user's profile"""
    db = get_database()
    
    update_data = user_update.dict(exclude_unset=True)
    
    if "password" in update_data:
        update_data["password"] = get_password_hash(update_data["password"])
    
    if "email" in update_data:
        # Check if email is already taken
        existing = await db.users.find_one({
            "email": update_data["email"],
            "_id": {"$ne": current_user.id}
        })
        if existing:
            raise ValidationError("Email already registered")
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.users.update_one(
        {"_id": current_user.id},
        {"$set": update_data}
    )
    
    # Fetch updated user
    updated_user = await db.users.find_one({"_id": current_user.id})
    logger.info(f"User profile updated: {current_user.username}")
    
    return UserResponse(**updated_user)

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, current_user: User = Depends(get_current_user)):
    """Get user by ID (admin only)"""
    if not current_user.is_admin:
        raise ValidationError("Admin access required")
    
    db = get_database()
    user_data = await db.users.find_one({"_id": user_id})
    
    if not user_data:
        raise NotFoundError("User not found")
    
    return UserResponse(**user_data)

