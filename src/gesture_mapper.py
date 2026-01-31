"""
Gesture-to-Action Mapping
Maps recognized gestures to mouse actions
"""

import pyautogui
import numpy as np
import time
import config

class GestureMapper:
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
        
        # State tracking
        self.last_gesture = None
        self.last_gesture_time = 0
        self.click_hold_start = None
        self.drag_start = None
        self.last_cursor_pos = None
        
        # Smoothing for cursor movement
        self.cursor_history = []
        self.history_size = 3
        
        # Disable pyautogui failsafe for smoother operation
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.01  # Minimal pause between actions
    
    def landmarks_to_screen_coords(self, landmarks):
        """Convert normalized landmarks to screen coordinates"""
        # Use index finger tip (landmark 8) for cursor position
        landmarks_3d = np.array(landmarks).reshape(-1, 3)
        index_tip = landmarks_3d[8]  # Index finger tip
        
        # Map normalized coordinates to screen
        # Invert Y coordinate (MediaPipe Y increases downward, screen Y increases upward)
        x = int(index_tip[0] * self.screen_width)
        y = int((1 - index_tip[1]) * self.screen_height)
        
        # Clamp to screen bounds
        x = max(0, min(x, self.screen_width - 1))
        y = max(0, min(y, self.screen_height - 1))
        
        return x, y
    
    def smooth_cursor_position(self, x, y):
        """Apply smoothing to cursor movement"""
        self.cursor_history.append((x, y))
        if len(self.cursor_history) > self.history_size:
            self.cursor_history.pop(0)
        
        if len(self.cursor_history) >= 2:
            # Weighted average with more weight on recent positions
            weights = np.linspace(0.5, 1.0, len(self.cursor_history))
            weights = weights / weights.sum()
            
            avg_x = sum(x * w for (x, _), w in zip(self.cursor_history, weights))
            avg_y = sum(y * w for (_, y), w in zip(self.cursor_history, weights))
            
            return int(avg_x), int(avg_y)
        
        return x, y
    
    def execute_gesture(self, gesture_id, landmarks):
        """Execute action based on recognized gesture"""
        current_time = time.time()
        
        # Gesture 0: Idle - no action
        if gesture_id == 0:
            self.last_gesture = None
            self.click_hold_start = None
            self.drag_start = None
            return
        
        # Gesture 1: Point - move cursor
        elif gesture_id == 1:
            x, y = self.landmarks_to_screen_coords(landmarks)
            x, y = self.smooth_cursor_position(x, y)
            pyautogui.moveTo(x, y, duration=0.01)
            self.last_cursor_pos = (x, y)
        
        # Gesture 2: Click - left click
        elif gesture_id == 2:
            if self.last_gesture != 2:
                self.click_hold_start = current_time
            
            # Hold gesture for specified duration before clicking
            if current_time - self.click_hold_start >= config.CLICK_HOLD_DURATION:
                x, y = self.landmarks_to_screen_coords(landmarks)
                x, y = self.smooth_cursor_position(x, y)
                pyautogui.click(x, y)
                self.click_hold_start = None  # Reset after click
        
        # Gesture 3: Right click
        elif gesture_id == 3:
            if self.last_gesture != 3:
                self.click_hold_start = current_time
            
            if current_time - self.click_hold_start >= config.CLICK_HOLD_DURATION:
                x, y = self.landmarks_to_screen_coords(landmarks)
                x, y = self.smooth_cursor_position(x, y)
                pyautogui.rightClick(x, y)
                self.click_hold_start = None
        
        # Gesture 4: Scroll up
        elif gesture_id == 4:
            if self.last_gesture != 4:
                pyautogui.scroll(config.SCROLL_SENSITIVITY)
        
        # Gesture 5: Scroll down
        elif gesture_id == 5:
            if self.last_gesture != 5:
                pyautogui.scroll(-config.SCROLL_SENSITIVITY)
        
        # Gesture 6: Drag
        elif gesture_id == 6:
            if self.last_gesture != 6:
                # Start drag
                x, y = self.landmarks_to_screen_coords(landmarks)
                x, y = self.smooth_cursor_position(x, y)
                pyautogui.mouseDown(x, y, button='left')
                self.drag_start = (x, y)
            else:
                # Continue drag
                x, y = self.landmarks_to_screen_coords(landmarks)
                x, y = self.smooth_cursor_position(x, y)
                pyautogui.moveTo(x, y, duration=0.01)
        
        # Handle gesture transitions
        if self.last_gesture == 6 and gesture_id != 6:
            # End drag
            pyautogui.mouseUp(button='left')
            self.drag_start = None
        
        self.last_gesture = gesture_id
        self.last_gesture_time = current_time
    
    def cleanup(self):
        """Cleanup on exit"""
        # Release any held mouse buttons
        if self.drag_start is not None:
            pyautogui.mouseUp(button='left')
        
        print("Gesture mapper cleaned up")

