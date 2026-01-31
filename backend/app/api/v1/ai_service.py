"""
AI Service Integration Endpoints
"""

from fastapi import APIRouter, Depends
from typing import Optional
import logging

from app.core.auth import get_current_user, get_optional_user
from app.services.ai_service_client import get_ai_client
from app.models.user import User

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/health")
async def ai_service_health():
    """Check AI service health"""
    ai_client = get_ai_client()
    is_healthy = await ai_client.health_check()
    
    return {
        "status": "healthy" if is_healthy else "unhealthy",
        "service": "ai-model-service"
    }

@router.get("/stats")
async def ai_service_stats(current_user: User = Depends(get_optional_user)):
    """Get AI service statistics"""
    ai_client = get_ai_client()
    stats = await ai_client.get_stats()
    
    if stats:
        return stats
    else:
        return {"error": "Failed to get AI service stats"}

