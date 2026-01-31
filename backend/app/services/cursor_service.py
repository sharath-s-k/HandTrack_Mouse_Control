"""
Cursor Control Service
Uses PyAutoGUI for OS-level mouse control
"""

import pyautogui
import logging
from typing import Optional, Tuple
from app.models.gesture import CursorCommand
from config import settings

logger = logging.getLogger(__name__)

class CursorService:
    """Service for controlling mouse cursor"""
    
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
        self.cursor_history = []
        self.history_size = 3
        self.drag_active = False
        
        # Disable failsafe for smoother operation
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.01
        
        logger.info(f"Cursor service initialized. Screen size: {self.screen_width}x{self.screen_height}")
    
    def smooth_cursor_position(self, x: float, y: float) -> Tuple[int, int]:
        """Apply smoothing to cursor movement"""
        # Clamp coordinates to screen bounds
        x = max(0, min(x, self.screen_width - 1))
        y = max(0, min(y, self.screen_height - 1))
        
        self.cursor_history.append((x, y))
        if len(self.cursor_history) > self.history_size:
            self.cursor_history.pop(0)
        
        if len(self.cursor_history) >= 2:
            # Weighted average with more weight on recent positions
            weights = [i / sum(range(1, len(self.cursor_history) + 1)) 
                      for i in range(1, len(self.cursor_history) + 1)]
            
            avg_x = sum(x * w for (x, _), w in zip(self.cursor_history, weights))
            avg_y = sum(y * w for (_, y), w in zip(self.cursor_history, weights))
            
            return int(avg_x), int(avg_y)
        
        return int(x), int(y)
    
    async def execute_command(self, command: CursorCommand) -> dict:
        """Execute a cursor command"""
        try:
            if command.action == "move":
                if command.x is not None and command.y is not None:
                    x, y = self.smooth_cursor_position(command.x, command.y)
                    pyautogui.moveTo(x, y, duration=0.01)
                    return {"status": "success", "action": "move", "x": x, "y": y}
            
            elif command.action == "click":
                button = command.button or "left"
                if command.x is not None and command.y is not None:
                    x, y = self.smooth_cursor_position(command.x, command.y)
                    pyautogui.click(x, y, button=button)
                else:
                    pyautogui.click(button=button)
                return {"status": "success", "action": "click", "button": button}
            
            elif command.action == "right_click":
                if command.x is not None and command.y is not None:
                    x, y = self.smooth_cursor_position(command.x, command.y)
                    pyautogui.rightClick(x, y)
                else:
                    pyautogui.rightClick()
                return {"status": "success", "action": "right_click"}
            
            elif command.action == "scroll":
                amount = command.scroll_amount or settings.SCROLL_SENSITIVITY
                pyautogui.scroll(amount)
                return {"status": "success", "action": "scroll", "amount": amount}
            
            elif command.action == "drag":
                if command.x is not None and command.y is not None:
                    x, y = self.smooth_cursor_position(command.x, command.y)
                    if not self.drag_active:
                        pyautogui.mouseDown(x, y, button='left')
                        self.drag_active = True
                    else:
                        pyautogui.moveTo(x, y, duration=0.01)
                else:
                    if self.drag_active:
                        pyautogui.mouseUp(button='left')
                        self.drag_active = False
                return {"status": "success", "action": "drag", "active": self.drag_active}
            
            return {"status": "error", "message": "Unknown action"}
            
        except Exception as e:
            logger.error(f"Error executing cursor command: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}
    
    def stop_drag(self):
        """Stop any active drag operation"""
        if self.drag_active:
            pyautogui.mouseUp(button='left')
            self.drag_active = False

# Global cursor service instance
cursor_service = CursorService()

