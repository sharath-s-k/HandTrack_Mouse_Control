"""
AI Model Service
Exposes the trained gesture recognition model as a service
"""

import numpy as np
import tensorflow as tf
import logging
import os
from typing import Optional, Dict, List
import time
from pathlib import Path

logger = logging.getLogger(__name__)

class GestureModelService:
    """Service for gesture recognition model inference"""
    
    def __init__(self, model_path: Optional[str] = None, preprocessor_path: Optional[str] = None):
        """
        Initialize the model service
        
        Args:
            model_path: Path to saved model file
            preprocessor_path: Path to preprocessor pickle file
        """
        self.model = None
        self.preprocessor = None
        self.is_loaded = False
        self.inference_times = []
        self.model_path = model_path or self._find_model_path()
        self.preprocessor_path = preprocessor_path or self._find_preprocessor_path()
        
        self.load_model()
    
    def _find_model_path(self) -> Optional[str]:
        """Find model path in common locations"""
        possible_paths = [
            "../models/gesture_model.h5",
            "models/gesture_model.h5",
            os.path.join(os.path.dirname(__file__), "../models/gesture_model.h5")
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def _find_preprocessor_path(self) -> Optional[str]:
        """Find preprocessor path in common locations"""
        possible_paths = [
            "../models/preprocessor.pkl",
            "models/preprocessor.pkl",
            os.path.join(os.path.dirname(__file__), "../models/preprocessor.pkl")
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def load_model(self):
        """Load the trained model and preprocessor"""
        try:
            if not self.model_path or not os.path.exists(self.model_path):
                logger.warning(f"Model not found at {self.model_path}")
                return False
            
            # Load model
            self.model = tf.keras.models.load_model(self.model_path)
            logger.info(f"Model loaded from {self.model_path}")
            
            # Load preprocessor
            if self.preprocessor_path and os.path.exists(self.preprocessor_path):
                import pickle
                import sys
                # Add parent directory to path for imports
                parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                if parent_dir not in sys.path:
                    sys.path.insert(0, parent_dir)
                
                with open(self.preprocessor_path, 'rb') as f:
                    preprocessor_state = pickle.load(f)
                    from src.preprocessing import DataPreprocessor
                    self.preprocessor = DataPreprocessor()
                    self.preprocessor.scaler = preprocessor_state['scaler']
                    self.preprocessor.is_fitted = preprocessor_state['is_fitted']
                logger.info(f"Preprocessor loaded from {self.preprocessor_path}")
            
            self.is_loaded = True
            
            # Warmup inference
            self._warmup()
            
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}", exc_info=True)
            self.is_loaded = False
            return False
    
    def _warmup(self):
        """Warmup the model with dummy inference"""
        try:
            dummy_input = np.random.normal(0, 1, (1, 63))
            _ = self.model.predict(dummy_input, verbose=0)
            logger.info("Model warmup completed")
        except Exception as e:
            logger.warning(f"Warmup failed: {e}")
    
    def preprocess_landmarks(self, landmarks: List[float]) -> np.ndarray:
        """
        Preprocess landmarks for model input
        
        Args:
            landmarks: List of 63 landmark coordinates (21 points × 3 coords)
        
        Returns:
            Preprocessed numpy array
        """
        if not self.preprocessor:
            # Fallback normalization
            landmarks_array = np.array(landmarks).reshape(-1, 3)
            wrist = landmarks_array[0]
            normalized = landmarks_array - wrist
            max_val = np.max(np.abs(normalized))
            if max_val > 0:
                normalized = normalized / max_val
            return normalized.flatten()
        
        return self.preprocessor.preprocess_single(landmarks)
    
    def predict(self, landmarks: List[float]) -> Dict:
        """
        Predict gesture from landmarks
        
        Args:
            landmarks: List of 63 landmark coordinates
        
        Returns:
            Dictionary with prediction results
        """
        if not self.is_loaded:
            return {
                "error": "Model not loaded",
                "gesture_id": 0,
                "confidence": 0.0
            }
        
        try:
            start_time = time.time()
            
            # Preprocess
            preprocessed = self.preprocess_landmarks(landmarks)
            
            # Predict
            prediction = self.model.predict(
                np.array([preprocessed]),
                verbose=0
            )[0]
            
            gesture_id = int(np.argmax(prediction))
            confidence = float(prediction[gesture_id])
            
            inference_time = (time.time() - start_time) * 1000  # ms
            self.inference_times.append(inference_time)
            
            # Keep only last 100 inference times
            if len(self.inference_times) > 100:
                self.inference_times.pop(0)
            
            return {
                "gesture_id": gesture_id,
                "confidence": confidence,
                "probabilities": prediction.tolist(),
                "inference_time_ms": inference_time,
                "avg_inference_time_ms": np.mean(self.inference_times) if self.inference_times else 0
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {e}", exc_info=True)
            return {
                "error": str(e),
                "gesture_id": 0,
                "confidence": 0.0
            }
    
    def get_stats(self) -> Dict:
        """Get model service statistics"""
        return {
            "is_loaded": self.is_loaded,
            "model_path": self.model_path,
            "preprocessor_path": self.preprocessor_path,
            "avg_inference_time_ms": np.mean(self.inference_times) if self.inference_times else 0,
            "min_inference_time_ms": np.min(self.inference_times) if self.inference_times else 0,
            "max_inference_time_ms": np.max(self.inference_times) if self.inference_times else 0,
            "total_predictions": len(self.inference_times)
        }

# Global model service instance
_model_service: Optional[GestureModelService] = None

def get_model_service() -> GestureModelService:
    """Get or create model service instance"""
    global _model_service
    if _model_service is None:
        _model_service = GestureModelService()
    return _model_service

