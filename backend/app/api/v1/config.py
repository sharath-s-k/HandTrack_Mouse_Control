"""
Configuration API Endpoints
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Dict, Any
import logging

from app.core.auth import get_current_user
from app.models.user import User
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

class ConfigResponse(BaseModel):
    """Configuration response model"""
    mouse_smoothing: float
    scroll_sensitivity: int
    click_hold_duration: float
    gesture_confidence_threshold: float
    prediction_history_size: int

@router.get("/", response_model=ConfigResponse)
async def get_config(current_user: User = Depends(get_current_user)):
    """Get system configuration"""
    return ConfigResponse(
        mouse_smoothing=settings.MOUSE_SMOOTHING,
        scroll_sensitivity=settings.SCROLL_SENSITIVITY,
        click_hold_duration=settings.CLICK_HOLD_DURATION,
        gesture_confidence_threshold=settings.GESTURE_CONFIDENCE_THRESHOLD,
        prediction_history_size=settings.PREDICTION_HISTORY_SIZE
    )

@router.get("/public")
async def get_public_config():
    """Get public configuration (no auth required)"""
    from app.services.cursor_service import cursor_service
    
    return {
        "gesture_names": {
            0: "idle",
            1: "point",
            2: "click",
            3: "right_click",
            4: "scroll_up",
            5: "scroll_down",
            6: "drag"
        },
        "screen_size": {
            "width": cursor_service.screen_width,
            "height": cursor_service.screen_height
        }
    }

