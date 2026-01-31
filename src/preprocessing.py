"""
Data Preprocessing Pipeline
Handles resize, normalization, and augmentation
"""

import numpy as np
import json
import os
import sys
from sklearn.preprocessing import StandardScaler

# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

import config

class DataPreprocessor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.is_fitted = False
    
    def normalize_landmarks(self, landmarks):
        """Normalize landmarks to [0, 1] range"""
        landmarks = np.array(landmarks).reshape(-1, 3)
        
        # Normalize relative to wrist (landmark 0)
        wrist = landmarks[0]
        normalized = landmarks - wrist
        
        # Scale to unit cube
        max_val = np.max(np.abs(normalized))
        if max_val > 0:
            normalized = normalized / max_val
        
        return normalized.flatten()
    
    def augment_landmarks(self, landmarks, augment_factor=1):
        """Apply data augmentation to landmarks"""
        augmented_data = [landmarks]
        
        if augment_factor <= 1:
            return augmented_data
        
        landmarks = np.array(landmarks).reshape(-1, 3)
        
        for _ in range(augment_factor - 1):
            # Random noise augmentation
            noise = np.random.normal(0, 0.02, landmarks.shape)
            augmented = landmarks + noise
            
            # Random rotation (small)
            angle = np.random.uniform(-5, 5) * np.pi / 180
            cos_a, sin_a = np.cos(angle), np.sin(angle)
            rotation_matrix = np.array([
                [cos_a, -sin_a, 0],
                [sin_a, cos_a, 0],
                [0, 0, 1]
            ])
            
            # Apply rotation around wrist
            wrist = augmented[0]
            centered = augmented - wrist
            rotated = (rotation_matrix @ centered.T).T
            augmented = rotated + wrist
            
            augmented_data.append(augmented.flatten())
        
        return augmented_data
    
    def load_and_preprocess_data(self, data_dir=None):
        """Load all collected data and preprocess"""
        if data_dir is None:
            data_dir = config.DATA_DIR
        
        all_data = []
        all_labels = []
        
        # Load all session JSON files
        for filename in os.listdir(data_dir):
            if filename.startswith("session_") and filename.endswith(".json"):
                filepath = os.path.join(data_dir, filename)
                
                with open(filepath, 'r') as f:
                    session = json.load(f)
                    
                    for entry in session.get("data", []):
                        landmarks = entry["landmarks"]
                        gesture = entry["gesture"]
                        
                        # Normalize landmarks
                        normalized = self.normalize_landmarks(landmarks)
                        
                        all_data.append(normalized)
                        all_labels.append(gesture)
        
        # Also load individual landmark files
        for filename in os.listdir(config.LANDMARKS_DIR):
            if filename.endswith(".json"):
                filepath = os.path.join(config.LANDMARKS_DIR, filename)
                
                try:
                    with open(filepath, 'r') as f:
                        entry = json.load(f)
                        
                        landmarks = entry["landmarks"]
                        gesture = entry["gesture"]
                        
                        normalized = self.normalize_landmarks(landmarks)
                        all_data.append(normalized)
                        all_labels.append(gesture)
                except:
                    continue
        
        if not all_data:
            raise ValueError("No data found! Please collect data first using data_collection.py")
        
        X = np.array(all_data)
        y = np.array(all_labels)
        
        # Fit scaler and transform
        X_scaled = self.scaler.fit_transform(X)
        self.is_fitted = True
        
        print(f"Loaded {len(X)} samples")
        print(f"Shape: {X_scaled.shape}")
        print(f"Labels distribution: {np.bincount(y)}")
        
        return X_scaled, y
    
    def preprocess_single(self, landmarks):
        """Preprocess a single landmark vector for inference"""
        normalized = self.normalize_landmarks(landmarks)
        
        if self.is_fitted:
            normalized = self.scaler.transform([normalized])[0]
        
        return normalized
    
    def save_preprocessor(self, filepath):
        """Save preprocessor state"""
        import pickle
        with open(filepath, 'wb') as f:
            pickle.dump({
                'scaler': self.scaler,
                'is_fitted': self.is_fitted
            }, f)
    
    def load_preprocessor(self, filepath):
        """Load preprocessor state"""
        import pickle
        with open(filepath, 'rb') as f:
            state = pickle.load(f)
            self.scaler = state['scaler']
            self.is_fitted = state['is_fitted']

