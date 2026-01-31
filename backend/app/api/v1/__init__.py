"""
API v1 Router
"""

from fastapi import APIRouter
from app.api.v1 import auth, gestures, cursor, sessions, config, users, ai_service

api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(gestures.router, prefix="/gestures", tags=["Gestures"])
api_router.include_router(cursor.router, prefix="/cursor", tags=["Cursor Control"])
api_router.include_router(sessions.router, prefix="/sessions", tags=["Sessions"])
api_router.include_router(config.router, prefix="/config", tags=["Configuration"])
api_router.include_router(ai_service.router, prefix="/ai", tags=["AI Service"])

