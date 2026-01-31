"""
Gesture Processing Service
Integrated with AI model service
"""

import logging
from typing import Optional
from datetime import datetime
from app.models.gesture import GestureData, GestureLog
from app.core.database import get_database
from app.services.ai_service_client import get_ai_client
from config import settings

logger = logging.getLogger(__name__)

GESTURE_NAMES = {
    0: "idle",
    1: "point",
    2: "click",
    3: "right_click",
    4: "scroll_up",
    5: "scroll_down",
    6: "drag"
}

class GestureService:
    """Service for processing gestures"""
    GESTURE_NAMES = GESTURE_NAMES
    
    def __init__(self):
        self.prediction_history = []
        self.history_size = settings.PREDICTION_HISTORY_SIZE
    
    def smooth_prediction(self, gesture_id: int, confidence: float) -> tuple:
        """Apply temporal smoothing to predictions"""
        self.prediction_history.append((gesture_id, confidence))
        
        if len(self.prediction_history) > self.history_size:
            self.prediction_history.pop(0)
        
        # Majority voting with confidence weighting
        if len(self.prediction_history) >= 3:
            gesture_counts = {}
            for gid, conf in self.prediction_history:
                if gid not in gesture_counts:
                    gesture_counts[gid] = []
                gesture_counts[gid].append(conf)
            
            # Weight by confidence
            best_gesture = max(
                gesture_counts.items(),
                key=lambda x: sum(x[1]) / len(x[1]) * len(x[1])
            )[0]
            
            avg_confidence = sum([
                conf for gid, conf in self.prediction_history 
                if gid == best_gesture
            ]) / len([conf for gid, conf in self.prediction_history if gid == best_gesture])
            
            return best_gesture, avg_confidence
        
        return gesture_id, confidence
    
    async def process_gesture(
        self, 
        gesture_data: GestureData,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        use_ai_service: bool = True
    ) -> dict:
        """
        Process a gesture and return action
        
        Args:
            gesture_data: Gesture data with landmarks
            user_id: User ID for logging
            session_id: Session ID for logging
            use_ai_service: Whether to use AI service for prediction
        """
        gesture_id = gesture_data.gesture_id
        confidence = gesture_data.confidence
        
        # If landmarks provided and AI service enabled, use AI for prediction
        if use_ai_service and gesture_data.landmarks and len(gesture_data.landmarks) == 63:
            ai_client = get_ai_client()
            ai_result = await ai_client.predict(gesture_data.landmarks)
            
            if ai_result:
                gesture_id = ai_result.get("gesture_id", gesture_id)
                confidence = ai_result.get("confidence", confidence)
                logger.debug(f"AI prediction: gesture_id={gesture_id}, confidence={confidence:.3f}")
        
        # Apply smoothing
        smoothed_id, smoothed_confidence = self.smooth_prediction(
            gesture_id,
            confidence
        )
        
        # Check confidence threshold
        if smoothed_confidence < settings.GESTURE_CONFIDENCE_THRESHOLD:
            return {
                "gesture_id": smoothed_id,
                "gesture_name": GESTURE_NAMES.get(smoothed_id, "unknown"),
                "confidence": smoothed_confidence,
                "action": None,
                "message": "Confidence below threshold"
            }
        
        gesture_name = GESTURE_NAMES.get(smoothed_id, "unknown")
        
        # Log gesture if user is authenticated
        if user_id:
            await self.log_gesture(
                user_id=user_id,
                session_id=session_id,
                gesture_id=smoothed_id,
                gesture_name=gesture_name,
                confidence=smoothed_confidence,
                landmarks=gesture_data.landmarks
            )
        
        # Map gesture to action
        action = self.map_gesture_to_action(smoothed_id)
        
        return {
            "gesture_id": smoothed_id,
            "gesture_name": gesture_name,
            "confidence": smoothed_confidence,
            "action": action,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def map_gesture_to_action(self, gesture_id: int) -> Optional[dict]:
        """Map gesture ID to cursor action"""
        action_map = {
            0: None,  # idle
            1: {"action": "move"},  # point
            2: {"action": "click", "button": "left"},  # click
            3: {"action": "right_click"},  # right_click
            4: {"action": "scroll", "scroll_amount": settings.SCROLL_SENSITIVITY},  # scroll_up
            5: {"action": "scroll", "scroll_amount": -settings.SCROLL_SENSITIVITY},  # scroll_down
            6: {"action": "drag"}  # drag
        }
        
        return action_map.get(gesture_id)
    
    async def log_gesture(
        self,
        user_id: str,
        session_id: Optional[str],
        gesture_id: int,
        gesture_name: str,
        confidence: float,
        landmarks: Optional[list] = None
    ):
        """Log gesture to database"""
        try:
            db = get_database()
            log_entry = GestureLog(
                user_id=user_id,
                session_id=session_id,
                gesture_id=gesture_id,
                gesture_name=gesture_name,
                confidence=confidence,
                landmarks=landmarks
            )
            
            await db.gesture_logs.insert_one(log_entry.dict(by_alias=True))
            
        except Exception as e:
            logger.error(f"Error logging gesture: {e}", exc_info=True)

# Global gesture service instance
gesture_service = GestureService()

