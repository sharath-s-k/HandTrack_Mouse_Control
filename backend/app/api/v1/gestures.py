"""
Gesture API Endpoints
"""

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from typing import List, Optional
import logging
import json
import base64
import io
from PIL import Image
import numpy as np
import pyautogui

from app.models.gesture import GestureData, GestureLogResponse, CursorCommand
from app.core.auth import get_current_user, get_optional_user
from app.core.database import get_database
from app.services.gesture_service import gesture_service
from app.services.session_service import session_service
from app.services.ai_service_client import get_ai_client
from app.services.cursor_service import cursor_service
from app.models.user import User

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/process")
async def process_gesture(
    gesture_data: GestureData,
    current_user: Optional[User] = Depends(get_optional_user)
):
    """Process a gesture and return action"""
    user_id = str(current_user.id) if current_user else None
    session_id = None  # Could be passed from client
    
    result = await gesture_service.process_gesture(
        gesture_data=gesture_data,
        user_id=user_id,
        session_id=session_id
    )
    
    return result

@router.get("/logs", response_model=List[GestureLogResponse])
async def get_gesture_logs(
    limit: int = 100,
    skip: int = 0,
    current_user: User = Depends(get_current_user)
):
    """Get gesture logs for current user"""
    db = get_database()
    
    logs = []
    async for log_data in db.gesture_logs.find(
        {"user_id": str(current_user.id)}
    ).sort("timestamp", -1).skip(skip).limit(limit):
        # Convert ObjectId to string for response
        log_data["_id"] = str(log_data["_id"])
        logs.append(GestureLogResponse(**log_data))
    
    return logs

@router.websocket("/ws")
async def gesture_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time gesture processing with AI integration"""
    await websocket.accept()
    logger.info("Gesture WebSocket connection established")
    
    ai_client = get_ai_client()
    screen_width, screen_height = pyautogui.size()
    
    try:
        while True:
            # Receive gesture data or frame
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Check if this is a frame or gesture data
            if message.get("type") == "frame" and message.get("data"):
                # Process frame data (base64 image)
                try:
                    # Decode base64 image
                    frame_data = message["data"]
                    if frame_data.startswith("data:image"):
                        # Remove data URI prefix
                        frame_data = frame_data.split(",")[1]
                    
                    image_bytes = base64.b64decode(frame_data)
                    image = Image.open(io.BytesIO(image_bytes))
                    
                    # Convert to numpy array
                    frame = np.array(image)
                    
                    # Call AI service to process frame
                    result = await ai_client.process_frame(frame)
                    
                    # Extract hand position from landmarks and control cursor
                    if result.get("landmarks") and len(result["landmarks"]) >= 6:
                        landmarks = result["landmarks"]
                        
                        # Get hand position (index 9 is the middle finger MCP)
                        # Using normalized coordinates (0-1), convert to screen coordinates
                        hand_x = landmarks[9 * 3] * screen_width
                        hand_y = landmarks[9 * 3 + 1] * screen_height
                        
                        gesture_id = result.get("gesture_id", 0)
                        confidence = result.get("confidence", 0.0)
                        
                        # Only control cursor if confidence is high enough
                        if confidence > 0.6:
                            # For pointing/moving gestures
                            if gesture_id == 1:  # point gesture
                                await cursor_service.execute_command(
                                    CursorCommand(action="move", x=hand_x, y=hand_y)
                                )
                            # For scroll up
                            elif gesture_id == 4:
                                await cursor_service.execute_command(
                                    CursorCommand(action="scroll", scroll_amount=5)
                                )
                            # For scroll down
                            elif gesture_id == 5:
                                await cursor_service.execute_command(
                                    CursorCommand(action="scroll", scroll_amount=-5)
                                )
                            # For click
                            elif gesture_id == 2:
                                await cursor_service.execute_command(
                                    CursorCommand(action="click", x=hand_x, y=hand_y, button="left")
                                )
                        
                        # Add cursor position to response
                        result["cursor_position"] = {
                            "x": int(hand_x),
                            "y": int(hand_y)
                        }
                    
                    # Send response with gesture and landmarks
                    await websocket.send_json(result)
                    
                except Exception as e:
                    logger.error(f"Error processing frame: {e}")
                    await websocket.send_json({
                        "gesture_id": 0,
                        "confidence": 0.0,
                        "landmarks": None,
                        "error": str(e)
                    })
            else:
                # Process gesture data normally
                result = await gesture_service.process_gesture(
                    gesture_data=GestureData(**message),
                    user_id=message.get("user_id"),
                    session_id=message.get("session_id"),
                    use_ai_service=True
                )
                
                # Send response
                await websocket.send_json(result)
            
    except WebSocketDisconnect:
        logger.info("Gesture WebSocket connection closed")
    except Exception as e:
        logger.error(f"Gesture WebSocket error: {e}", exc_info=True)
        try:
            await websocket.close()
        except:
            pass

