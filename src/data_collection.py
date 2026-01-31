"""
Dataset Collection Script
Collects hand gesture images and extracts landmarks using MediaPipe
"""

import cv2
import mediapipe as mp
import numpy as np
import os
import sys
import json
from datetime import datetime

# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

import config

class HandGestureCollector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=config.HAND_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.HAND_TRACKING_CONFIDENCE
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
    def extract_landmarks(self, image):
        """Extract hand landmarks from image"""
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.hands.process(image_rgb)
        
        landmarks = None
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = np.array([
                [lm.x, lm.y, lm.z] for lm in hand_landmarks.landmark
            ]).flatten()
        
        return landmarks, results
    
    def collect_dataset(self):
        """Interactive dataset collection"""
        cap = cv2.VideoCapture(0)  # Try default camera
        
        # Wait a moment for camera to initialize
        import time
        time.sleep(1)
        
        if not cap.isOpened():
            print("ERROR: Camera not found! Check if:")
            print("- Your camera is connected")
            print("- Camera permissions are granted")
            print("- Try a different camera index (1, 2, etc)")
            return
        
        print("\n=== Hand Gesture Dataset Collection ===")
        print(f"Gestures: {config.GESTURE_NAMES}")
        print("\nInstructions:")
        print("- Press number keys (0-6) to select gesture class")
        print("- Press SPACE to capture image")
        print("- Press 'q' to quit")
        print("- Press 's' to save current session\n")
        print("Camera opened successfully! Window should appear...")
        
        gesture_counts = {i: 0 for i in range(config.NUM_GESTURES)}
        current_gesture = 0
        session_data = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Extract landmarks
            landmarks, results = self.extract_landmarks(frame)
            
            # Draw hand landmarks
            if results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    results.multi_hand_landmarks[0],
                    self.mp_hands.HAND_CONNECTIONS
                )
            
            # Display information
            info_text = [
                f"Current Gesture: {config.GESTURE_NAMES[current_gesture]} ({current_gesture})",
                f"Collected: {gesture_counts[current_gesture]}",
                "",
                "Controls:",
                "0-6: Select gesture",
                "SPACE: Capture",
                "S: Save session",
                "Q: Quit"
            ]
            
            y_offset = 30
            for i, text in enumerate(info_text):
                cv2.putText(frame, text, (10, y_offset + i * 25),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            cv2.imshow('Data Collection', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('s'):
                self.save_session(session_data, gesture_counts)
                session_data = []
                gesture_counts = {i: 0 for i in range(config.NUM_GESTURES)}
                print("Session saved!")
            elif key >= ord('0') and key <= ord('6'):
                current_gesture = key - ord('0')
                print(f"Selected gesture: {config.GESTURE_NAMES[current_gesture]}")
            elif key == ord(' '):  # Spacebar
                if landmarks is not None:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    
                    # Save image
                    img_filename = f"gesture_{current_gesture}_{timestamp}.jpg"
                    img_path = os.path.join(config.RAW_DATA_DIR, img_filename)
                    cv2.imwrite(img_path, frame)
                    
                    # Save landmarks
                    landmark_filename = f"landmark_{current_gesture}_{timestamp}.json"
                    landmark_path = os.path.join(config.LANDMARKS_DIR, landmark_filename)
                    
                    data_entry = {
                        "gesture": int(current_gesture),
                        "gesture_name": config.GESTURE_NAMES[current_gesture],
                        "landmarks": landmarks.tolist(),
                        "image_path": img_path,
                        "timestamp": timestamp
                    }
                    
                    with open(landmark_path, 'w') as f:
                        json.dump(data_entry, f)
                    
                    session_data.append(data_entry)
                    gesture_counts[current_gesture] += 1
                    print(f"Captured: {config.GESTURE_NAMES[current_gesture]} ({gesture_counts[current_gesture]})")
                else:
                    print("No hand detected! Please show your hand to the camera.")
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Save final session
        if session_data:
            self.save_session(session_data, gesture_counts)
        
        print("\nCollection complete!")
        print(f"Total images collected: {sum(gesture_counts.values())}")
    
    def save_session(self, session_data, gesture_counts):
        """Save collected data to JSON file"""
        if not session_data:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_file = os.path.join(config.DATA_DIR, f"session_{timestamp}.json")
        
        session_info = {
            "timestamp": timestamp,
            "gesture_counts": gesture_counts,
            "total_samples": sum(gesture_counts.values()),
            "data": session_data
        }
        
        with open(session_file, 'w') as f:
            json.dump(session_info, f, indent=2)
        
        print(f"Session saved to {session_file}")

if __name__ == "__main__":
    collector = HandGestureCollector()
    collector.collect_dataset()

