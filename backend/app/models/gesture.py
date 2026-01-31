"""
Gesture Models
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId
from app.models.user import PyObjectId

class GestureData(BaseModel):
    """Gesture data from client"""
    gesture_id: int = Field(..., ge=0, le=6)
    confidence: float = Field(..., ge=0.0, le=1.0)
    landmarks: Optional[List[float]] = None
    timestamp: Optional[datetime] = None

class CursorCommand(BaseModel):
    """Cursor control command"""
    action: str = Field(..., pattern="^(move|click|right_click|scroll|drag)$")
    x: Optional[float] = None
    y: Optional[float] = None
    scroll_amount: Optional[int] = None
    button: Optional[str] = Field(None, pattern="^(left|right|middle)$")

class GestureLog(BaseModel):
    """Gesture log entry"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    user_id: str
    session_id: Optional[str] = None
    gesture_id: int
    gesture_name: str
    confidence: float
    landmarks: Optional[List[float]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class GestureLogResponse(BaseModel):
    """Gesture log response"""
    id: str = Field(..., alias="_id")
    user_id: str
    session_id: Optional[str]
    gesture_id: int
    gesture_name: str
    confidence: float
    timestamp: datetime
    
    class Config:
        populate_by_name = True

