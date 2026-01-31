"""
Session Model
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from bson import ObjectId
from app.models.user import PyObjectId

class SessionBase(BaseModel):
    user_id: str
    session_id: str
    expires_at: datetime
    metadata: Optional[Dict[str, Any]] = {}

class SessionCreate(SessionBase):
    pass

class Session(SessionBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_activity: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class SessionResponse(BaseModel):
    id: str
    session_id: str
    user_id: str
    created_at: datetime
    last_activity: datetime
    expires_at: datetime
    metadata: Dict[str, Any]

