"""
Event-Driven Communication Bus
Manages events between components
"""

import asyncio
import logging
from typing import Dict, List, Callable, Any
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)

class EventType(Enum):
    """Event types"""
    GESTURE_DETECTED = "gesture_detected"
    CURSOR_MOVE = "cursor_move"
    CURSOR_CLICK = "cursor_click"
    GESTURE_PROCESSED = "gesture_processed"
    AI_PREDICTION = "ai_prediction"
    ERROR = "error"
    STATUS_UPDATE = "status_update"

class EventBus:
    """Event bus for component communication"""
    
    def __init__(self):
        self.subscribers: Dict[EventType, List[Callable]] = {}
        self.event_history: List[Dict] = []
        self.max_history = 100
    
    def subscribe(self, event_type: EventType, callback: Callable):
        """Subscribe to an event type"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)
        logger.debug(f"Subscribed to {event_type.value}")
    
    def unsubscribe(self, event_type: EventType, callback: Callable):
        """Unsubscribe from an event type"""
        if event_type in self.subscribers:
            try:
                self.subscribers[event_type].remove(callback)
            except ValueError:
                pass
    
    async def publish(self, event_type: EventType, data: Any):
        """Publish an event"""
        event = {
            "type": event_type.value,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Add to history
        self.event_history.append(event)
        if len(self.event_history) > self.max_history:
            self.event_history.pop(0)
        
        # Notify subscribers
        if event_type in self.subscribers:
            tasks = []
            for callback in self.subscribers[event_type]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        tasks.append(callback(data))
                    else:
                        callback(data)
                except Exception as e:
                    logger.error(f"Error in event callback: {e}", exc_info=True)
            
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
    
    def get_history(self, event_type: Optional[EventType] = None) -> List[Dict]:
        """Get event history"""
        if event_type:
            return [
                e for e in self.event_history 
                if e["type"] == event_type.value
            ]
        return self.event_history

# Global event bus instance
_event_bus: Optional[EventBus] = None

def get_event_bus() -> EventBus:
    """Get or create event bus"""
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus

