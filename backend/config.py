"""
Backend Configuration
"""

import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    # Database
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "virtual_mouse_db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8080"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    # Mouse Control
    MOUSE_SMOOTHING: float = 0.7
    SCROLL_SENSITIVITY: int = 3
    CLICK_HOLD_DURATION: float = 0.3
    
    # Gesture Recognition
    GESTURE_CONFIDENCE_THRESHOLD: float = 0.7
    PREDICTION_HISTORY_SIZE: int = 5
    
    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        env_file_encoding = "utf-8-sig"  # Handle BOM

settings = Settings()

