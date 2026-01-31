"""
Dataset Loader
Handles loading and splitting of preprocessed data
"""

import numpy as np
from sklearn.model_selection import train_test_split
import sys
import os

# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from src.preprocessing import DataPreprocessor
import config

class GestureDataset:
    def __init__(self, preprocessor=None):
        if preprocessor is None:
            self.preprocessor = DataPreprocessor()
        else:
            self.preprocessor = preprocessor
        
        self.X_train = None
        self.X_val = None
        self.X_test = None
        self.y_train = None
        self.y_val = None
        self.y_test = None
    
    def load_and_split(self, test_size=None, val_size=None, random_state=42):
        """
        Load data and split into train/validation/test sets
        
        Args:
            test_size: Proportion of data for test set
            val_size: Proportion of remaining data for validation set
            random_state: Random seed for reproducibility
        """
        if test_size is None:
            test_size = config.TEST_SPLIT
        if val_size is None:
            val_size = config.VALIDATION_SPLIT
        
        # Load and preprocess data
        X, y = self.preprocessor.load_and_preprocess_data()
        
        # First split: separate test set
        X_temp, self.X_test, y_temp, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Second split: separate train and validation
        val_size_adjusted = val_size / (1 - test_size)
        self.X_train, self.X_val, self.y_train, self.y_val = train_test_split(
            X_temp, y_temp, test_size=val_size_adjusted, 
            random_state=random_state, stratify=y_temp
        )
        
        print("\n" + "="*60)
        print("DATASET SPLIT")
        print("="*60)
        print(f"Training set:   {len(self.X_train)} samples ({len(self.X_train)/len(X)*100:.1f}%)")
        print(f"Validation set: {len(self.X_val)} samples ({len(self.X_val)/len(X)*100:.1f}%)")
        print(f"Test set:       {len(self.X_test)} samples ({len(self.X_test)/len(X)*100:.1f}%)")
        print("="*60)
        
        # Print class distribution
        print("\nClass Distribution:")
        for split_name, y_split in [("Train", self.y_train), 
                                    ("Val", self.y_val), 
                                    ("Test", self.y_test)]:
            print(f"\n{split_name}:")
            for gesture_id, gesture_name in config.GESTURE_NAMES.items():
                count = np.sum(y_split == gesture_id)
                print(f"  {gesture_name}: {count}")
    
    def get_train_data(self):
        """Get training data"""
        return self.X_train, self.y_train
    
    def get_val_data(self):
        """Get validation data"""
        return self.X_val, self.y_val
    
    def get_test_data(self):
        """Get test data"""
        return self.X_test, self.y_test
    
    def get_class_weights(self):
        """Calculate class weights for imbalanced datasets"""
        from sklearn.utils.class_weight import compute_class_weight
        
        classes = np.unique(self.y_train)
        weights = compute_class_weight(
            'balanced',
            classes=classes,
            y=self.y_train
        )
        
        class_weights = dict(zip(classes, weights))
        return class_weights

