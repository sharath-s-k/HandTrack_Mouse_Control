"""
Cursor Control API Endpoints
"""

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
import logging
import json

from app.models.gesture import CursorCommand
from app.core.auth import get_current_user, get_optional_user
from app.services.cursor_service import cursor_service
from app.models.user import User

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/command")
async def execute_cursor_command(
    command: CursorCommand,
    current_user: User = Depends(get_optional_user)
):
    """Execute a cursor control command"""
    result = await cursor_service.execute_command(command)
    
    if current_user:
        logger.info(f"Cursor command executed by {current_user.username}: {command.action}")
    
    return result

@router.websocket("/ws")
async def cursor_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time cursor control"""
    await websocket.accept()
    logger.info("Cursor WebSocket connection established")
    
    try:
        while True:
            # Receive command
            data = await websocket.receive_text()
            command_data = json.loads(data)
            
            # Execute command
            command = CursorCommand(**command_data)
            result = await cursor_service.execute_command(command)
            
            # Send response
            await websocket.send_json(result)
            
    except WebSocketDisconnect:
        logger.info("Cursor WebSocket connection closed")
        cursor_service.stop_drag()
    except Exception as e:
        logger.error(f"Cursor WebSocket error: {e}", exc_info=True)
        cursor_service.stop_drag()
        await websocket.close()

