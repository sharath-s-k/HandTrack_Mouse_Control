"""
Session Management Endpoints
"""

from fastapi import APIRouter, Depends
from typing import List
import logging

from app.models.session import SessionResponse
from app.core.auth import get_current_user
from app.services.session_service import session_service
from app.models.user import User

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/create", response_model=SessionResponse)
async def create_session(
    expires_in_minutes: int = 60,
    current_user: User = Depends(get_current_user)
):
    """Create a new session"""
    session = await session_service.create_session(
        user_id=str(current_user.id),
        expires_in_minutes=expires_in_minutes
    )
    
    return SessionResponse(**session.dict())

@router.get("/", response_model=List[SessionResponse])
async def get_my_sessions(current_user: User = Depends(get_current_user)):
    """Get all sessions for current user"""
    sessions = await session_service.get_user_sessions(str(current_user.id))
    return [SessionResponse(**session.dict()) for session in sessions]

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get session by ID"""
    session = await session_service.get_session(session_id)
    
    if not session:
        from app.core.exceptions import NotFoundError
        raise NotFoundError("Session not found")
    
    # Verify session belongs to user
    if str(session.user_id) != str(current_user.id) and not current_user.is_admin:
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("Access denied")
    
    return SessionResponse(**session.dict())

@router.delete("/{session_id}")
async def delete_session(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete a session"""
    session = await session_service.get_session(session_id)
    
    if not session:
        from app.core.exceptions import NotFoundError
        raise NotFoundError("Session not found")
    
    # Verify session belongs to user
    if str(session.user_id) != str(current_user.id) and not current_user.is_admin:
        from app.core.exceptions import AuthorizationError
        raise AuthorizationError("Access denied")
    
    deleted = await session_service.delete_session(session_id)
    
    return {"deleted": deleted, "session_id": session_id}

