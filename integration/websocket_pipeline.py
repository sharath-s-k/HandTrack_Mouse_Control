"""
WebSocket Pipeline for Real-time Communication
Handles streaming data between frontend, backend, and AI service
"""

import asyncio
import json
import logging
from typing import Callable, Optional, Dict, Any
from datetime import datetime
import time

logger = logging.getLogger(__name__)

class WebSocketPipeline:
    """Pipeline for managing WebSocket data flow"""
    
    def __init__(self):
        self.buffer_size = 10
        self.max_latency_ms = 50
        self.frame_buffer = []
        self.last_process_time = 0
        self.fps_counter = 0
        self.fps_start_time = time.time()
    
    def add_frame(self, frame_data: Dict[str, Any]):
        """Add frame to buffer"""
        self.frame_buffer.append({
            **frame_data,
            "timestamp": time.time()
        })
        
        # Keep buffer size limited
        if len(self.frame_buffer) > self.buffer_size:
            self.frame_buffer.pop(0)
    
    def get_latest_frame(self) -> Optional[Dict[str, Any]]:
        """Get latest frame from buffer"""
        if self.frame_buffer:
            return self.frame_buffer[-1]
        return None
    
    def should_process(self) -> bool:
        """Check if should process based on latency"""
        current_time = time.time()
        time_since_last = (current_time - self.last_process_time) * 1000
        
        if time_since_last >= self.max_latency_ms:
            self.last_process_time = current_time
            return True
        return False
    
    def update_fps(self):
        """Update FPS counter"""
        self.fps_counter += 1
        elapsed = time.time() - self.fps_start_time
        if elapsed >= 1.0:
            fps = self.fps_counter / elapsed
            self.fps_counter = 0
            self.fps_start_time = time.time()
            return fps
        return None

class GesturePipeline(WebSocketPipeline):
    """Pipeline for gesture processing"""
    
    def __init__(self, ai_client, gesture_service):
        super().__init__()
        self.ai_client = ai_client
        self.gesture_service = gesture_service
        self.prediction_history = []
        self.history_size = 5
    
    async def process_frame(
        self,
        landmarks: list,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process a frame through the pipeline"""
        start_time = time.time()
        
        # Step 1: AI Prediction
        ai_result = await self.ai_client.predict(landmarks)
        
        if not ai_result:
            return {
                "error": "AI prediction failed",
                "gesture_id": 0,
                "confidence": 0.0
            }
        
        gesture_id = ai_result.get("gesture_id", 0)
        confidence = ai_result.get("confidence", 0.0)
        
        # Step 2: Smoothing
        self.prediction_history.append((gesture_id, confidence))
        if len(self.prediction_history) > self.history_size:
            self.prediction_history.pop(0)
        
        smoothed_id, smoothed_confidence = self._smooth_prediction()
        
        # Step 3: Action Mapping
        action = self.gesture_service.map_gesture_to_action(smoothed_id)
        
        # Step 4: Logging (async, non-blocking)
        if user_id:
            from app.services.gesture_service import GESTURE_NAMES
            asyncio.create_task(
                self.gesture_service.log_gesture(
                    user_id=user_id,
                    session_id=session_id,
                    gesture_id=smoothed_id,
                    gesture_name=GESTURE_NAMES.get(smoothed_id, "unknown"),
                    confidence=smoothed_confidence,
                    landmarks=landmarks
                )
            )
        
        processing_time = (time.time() - start_time) * 1000
        
        from app.services.gesture_service import GESTURE_NAMES
        
        return {
            "gesture_id": smoothed_id,
            "gesture_name": GESTURE_NAMES.get(smoothed_id, "unknown"),
            "confidence": smoothed_confidence,
            "action": action,
            "processing_time_ms": processing_time,
            "ai_inference_time_ms": ai_result.get("inference_time_ms", 0),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _smooth_prediction(self) -> tuple:
        """Apply temporal smoothing"""
        if len(self.prediction_history) < 3:
            if self.prediction_history:
                return self.prediction_history[-1]
            return (0, 0.0)
        
        # Majority voting with confidence weighting
        gesture_counts = {}
        for gid, conf in self.prediction_history:
            if gid not in gesture_counts:
                gesture_counts[gid] = []
            gesture_counts[gid].append(conf)
        
        best_gesture = max(
            gesture_counts.items(),
            key=lambda x: sum(x[1]) / len(x[1]) * len(x[1])
        )[0]
        
        avg_confidence = sum([
            conf for gid, conf in self.prediction_history 
            if gid == best_gesture
        ]) / len([conf for gid, conf in self.prediction_history if gid == best_gesture])
        
        return (best_gesture, avg_confidence)

class CursorPipeline(WebSocketPipeline):
    """Pipeline for cursor control"""
    
    def __init__(self, cursor_service):
        super().__init__()
        self.cursor_service = cursor_service
        self.command_queue = asyncio.Queue(maxsize=10)
    
    async def process_command(self, command: Dict[str, Any]) -> Dict[str, Any]:
        """Process cursor command"""
        try:
            from app.models.gesture import CursorCommand
            cursor_cmd = CursorCommand(**command)
            result = await self.cursor_service.execute_command(cursor_cmd)
            return result
        except Exception as e:
            logger.error(f"Error processing cursor command: {e}")
            return {"status": "error", "message": str(e)}
    
    async def queue_command(self, command: Dict[str, Any]):
        """Queue command for processing"""
        try:
            await self.command_queue.put(command)
        except asyncio.QueueFull:
            logger.warning("Command queue full, dropping command")
    
    async def process_queue(self):
        """Process queued commands"""
        while True:
            try:
                command = await asyncio.wait_for(
                    self.command_queue.get(),
                    timeout=0.1
                )
                await self.process_command(command)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error processing command queue: {e}")

