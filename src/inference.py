"""
Real-time Inference Script
Performs real-time gesture recognition with FPS optimization
"""

import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf
import time
import os
import sys

# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from src.preprocessing import DataPreprocessor
import config

class RealTimeGestureRecognizer:
    def __init__(self, model_path=None, preprocessor_path=None):
        if model_path is None:
            model_path = config.FINAL_MODEL_PATH
        if preprocessor_path is None:
            preprocessor_path = os.path.join(config.MODELS_DIR, "preprocessor.pkl")
        
        self.model_path = model_path
        self.preprocessor_path = preprocessor_path
        
        # Initialize MediaPipe
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=config.HAND_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.HAND_TRACKING_CONFIDENCE
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Load model and preprocessor
        self.model = None
        self.preprocessor = None
        self.load_model()
        
        # FPS tracking
        self.fps_history = []
        self.last_time = time.time()
        
        # Gesture prediction smoothing
        self.prediction_history = []
        self.history_size = 5
    
    def load_model(self):
        """Load trained model and preprocessor"""
        print("Loading model...")
        
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Model not found at {self.model_path}\n"
                "Please train the model first using train.py"
            )
        
        self.model = tf.keras.models.load_model(self.model_path)
        print(f"Model loaded from: {self.model_path}")
        
        self.preprocessor = DataPreprocessor()
        if os.path.exists(self.preprocessor_path):
            self.preprocessor.load_preprocessor(self.preprocessor_path)
            print(f"Preprocessor loaded from: {self.preprocessor_path}")
        else:
            print("Warning: Preprocessor not found. Using default normalization.")
    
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
    
    def predict_gesture(self, landmarks):
        """Predict gesture from landmarks"""
        if landmarks is None:
            return None, 0.0
        
        # Preprocess
        preprocessed = self.preprocessor.preprocess_single(landmarks)
        
        # Predict
        prediction = self.model.predict(
            np.array([preprocessed]), 
            verbose=0
        )[0]
        
        gesture_id = np.argmax(prediction)
        confidence = prediction[gesture_id]
        
        return int(gesture_id), float(confidence)
    
    def smooth_prediction(self, gesture_id, confidence):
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
                key=lambda x: np.mean(x[1]) * len(x[1])
            )[0]
            
            avg_confidence = np.mean([
                conf for gid, conf in self.prediction_history 
                if gid == best_gesture
            ])
            
            return best_gesture, avg_confidence
        
        return gesture_id, confidence
    
    def calculate_fps(self):
        """Calculate current FPS"""
        current_time = time.time()
        fps = 1.0 / (current_time - self.last_time)
        self.last_time = current_time
        
        self.fps_history.append(fps)
        if len(self.fps_history) > 30:
            self.fps_history.pop(0)
        
        avg_fps = np.mean(self.fps_history) if self.fps_history else fps
        return fps, avg_fps
    
    def run(self, use_gesture_mapper=False):
        """Run real-time inference"""
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        
        if not cap.isOpened():
            raise RuntimeError("Cannot open camera")
        
        print("\n" + "="*60)
        print("REAL-TIME GESTURE RECOGNITION")
        print("="*60)
        print("Press 'q' to quit")
        print("="*60 + "\n")
        
        # Initialize gesture mapper if requested
        gesture_mapper = None
        if use_gesture_mapper:
            from src.gesture_mapper import GestureMapper
            gesture_mapper = GestureMapper()
            print("Gesture-to-action mapping enabled")
        
        frame_count = 0
        
        try:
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
                
                # Predict gesture
                gesture_id = None
                confidence = 0.0
                
                if landmarks is not None:
                    gesture_id, confidence = self.predict_gesture(landmarks)
                    gesture_id, confidence = self.smooth_prediction(gesture_id, confidence)
                    
                    # Execute gesture action if mapper is enabled
                    if gesture_mapper and confidence >= config.INFERENCE_CONFIDENCE_THRESHOLD:
                        gesture_mapper.execute_gesture(gesture_id, landmarks)
                
                # Calculate FPS
                current_fps, avg_fps = self.calculate_fps()
                
                # Display information
                info_y = 30
                if gesture_id is not None:
                    gesture_name = config.GESTURE_NAMES[gesture_id]
                    color = (0, 255, 0) if confidence >= config.INFERENCE_CONFIDENCE_THRESHOLD else (0, 165, 255)
                    
                    cv2.putText(frame, f"Gesture: {gesture_name}", (10, info_y),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                    cv2.putText(frame, f"Confidence: {confidence:.2f}", (10, info_y + 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                else:
                    cv2.putText(frame, "No hand detected", (10, info_y),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                # FPS display
                fps_color = (0, 255, 0) if avg_fps >= config.INFERENCE_FPS_TARGET else (0, 165, 255)
                cv2.putText(frame, f"FPS: {avg_fps:.1f}", (10, frame.shape[0] - 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, fps_color, 2)
                
                cv2.imshow('Gesture Recognition', frame)
                
                frame_count += 1
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            
            if gesture_mapper:
                gesture_mapper.cleanup()
            
            print(f"\nProcessed {frame_count} frames")
            if self.fps_history:
                print(f"Average FPS: {np.mean(self.fps_history):.2f}")

def main():
    """Main inference function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Real-time gesture recognition')
    parser.add_argument('--control', action='store_true',
                       help='Enable gesture-to-mouse control')
    args = parser.parse_args()
    
    recognizer = RealTimeGestureRecognizer()
    
    try:
        recognizer.run(use_gesture_mapper=args.control)
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

