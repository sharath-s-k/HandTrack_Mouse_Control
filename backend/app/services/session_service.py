"""
Session Management Service
"""

import uuid
import logging
from datetime import datetime, timedelta
from typing import Optional
from app.models.session import Session, SessionCreate
from app.core.database import get_database
from config import settings

logger = logging.getLogger(__name__)

class SessionService:
    """Service for managing user sessions"""
    
    async def create_session(
        self,
        user_id: str,
        expires_in_minutes: int = 60,
        metadata: Optional[dict] = None
    ) -> Session:
        """Create a new session"""
        session_id = str(uuid.uuid4())
        expires_at = datetime.utcnow() + timedelta(minutes=expires_in_minutes)
        
        session_data = SessionCreate(
            user_id=user_id,
            session_id=session_id,
            expires_at=expires_at,
            metadata=metadata or {}
        )
        
        db = get_database()
        session_dict = session_data.dict()
        session_dict["created_at"] = datetime.utcnow()
        session_dict["last_activity"] = datetime.utcnow()
        
        await db.sessions.insert_one(session_dict)
        
        session = Session(**session_dict)
        logger.info(f"Session created: {session_id=}, user_id={user_id}")
        
        return session
    
    async def get_session(self, session_id: str) -> Optional[Session]:
        """Get session by ID"""
        db = get_database()
        session_data = await db.sessions.find_one({"session_id": session_id})
        
        if session_data:
            return Session(**session_data)
        return None
    
    async def update_session_activity(self, session_id: str):
        """Update session last activity timestamp"""
        db = get_database()
        await db.sessions.update_one(
            {"session_id": session_id},
            {"$set": {"last_activity": datetime.utcnow()}}
        )
    
    async def delete_session(self, session_id: str):
        """Delete a session"""
        db = get_database()
        result = await db.sessions.delete_one({"session_id": session_id})
        logger.info(f"Session deleted: {session_id}, deleted={result.deleted_count}")
        return result.deleted_count > 0
    
    async def get_user_sessions(self, user_id: str) -> list:
        """Get all active sessions for a user"""
        db = get_database()
        sessions = []
        async for session_data in db.sessions.find({"user_id": user_id}):
            sessions.append(Session(**session_data))
        return sessions
    
    async def cleanup_expired_sessions(self):
        """Clean up expired sessions"""
        db = get_database()
        result = await db.sessions.delete_many({
            "expires_at": {"$lt": datetime.utcnow()}
        })
        logger.info(f"Cleaned up {result.deleted_count} expired sessions")
        return result.deleted_count

# Global session service instance
session_service = SessionService()

