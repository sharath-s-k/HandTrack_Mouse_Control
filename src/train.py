"""
Training Script
Trains the gesture classification model
"""

import tensorflow as tf
from tensorflow import keras
import numpy as np
import os
import sys
import matplotlib.pyplot as plt
from datetime import datetime

# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from src.model import create_gesture_model, print_model_summary
from src.dataset_loader import GestureDataset
from src.preprocessing import DataPreprocessor
import config

class ModelTrainer:
    def __init__(self):
        self.model = None
        self.history = None
        self.dataset = None
        self.preprocessor = None
    
    def setup(self):
        """Setup dataset and model"""
        print("="*60)
        print("SETTING UP TRAINING")
        print("="*60)
        
        # Load dataset
        self.preprocessor = DataPreprocessor()
        self.dataset = GestureDataset(preprocessor=self.preprocessor)
        self.dataset.load_and_split()
        
        # Create model
        self.model = create_gesture_model(
            input_size=config.INPUT_SIZE,
            num_classes=config.NUM_GESTURES
        )
        
        print("\nModel Architecture:")
        print_model_summary(self.model)
    
    def train(self):
        """Train the model"""
        print("\n" + "="*60)
        print("TRAINING MODEL")
        print("="*60)
        
        # Get data
        X_train, y_train = self.dataset.get_train_data()
        X_val, y_val = self.dataset.get_val_data()
        
        # Callbacks
        callbacks = [
            # Early stopping
            keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=config.EARLY_STOPPING_PATIENCE,
                restore_best_weights=True,
                verbose=1
            ),
            
            # Model checkpoint
            keras.callbacks.ModelCheckpoint(
                config.MODEL_CHECKPOINT_PATH,
                monitor='val_loss',
                save_best_only=True,
                verbose=1
            ),
            
            # Reduce learning rate on plateau
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-6,
                verbose=1
            ),
            
            # CSV logger
            keras.callbacks.CSVLogger(
                os.path.join(config.MODELS_DIR, 'training_log.csv')
            )
        ]
        
        # Train model
        self.history = self.model.fit(
            X_train, y_train,
            batch_size=config.BATCH_SIZE,
            epochs=config.EPOCHS,
            validation_data=(X_val, y_val),
            callbacks=callbacks,
            verbose=1
        )
        
        print("\nTraining completed!")
    
    def save_model(self):
        """Save trained model and preprocessor"""
        print("\n" + "="*60)
        print("SAVING MODEL")
        print("="*60)
        
        # Save model
        self.model.save(config.FINAL_MODEL_PATH)
        print(f"Model saved to: {config.FINAL_MODEL_PATH}")
        
        # Save preprocessor
        preprocessor_path = os.path.join(config.MODELS_DIR, "preprocessor.pkl")
        self.preprocessor.save_preprocessor(preprocessor_path)
        print(f"Preprocessor saved to: {preprocessor_path}")
        
        # Save model info
        info = {
            "input_size": config.INPUT_SIZE,
            "num_classes": config.NUM_GESTURES,
            "gesture_names": config.GESTURE_NAMES,
            "training_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "final_train_accuracy": float(self.history.history['accuracy'][-1]),
            "final_val_accuracy": float(self.history.history['val_accuracy'][-1])
        }
        
        import json
        info_path = os.path.join(config.MODELS_DIR, "model_info.json")
        with open(info_path, 'w') as f:
            json.dump(info, f, indent=2)
        print(f"Model info saved to: {info_path}")
    
    def plot_training_history(self):
        """Plot training history"""
        if self.history is None:
            print("No training history available!")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        
        # Plot accuracy
        axes[0].plot(self.history.history['accuracy'], label='Train Accuracy')
        axes[0].plot(self.history.history['val_accuracy'], label='Val Accuracy')
        axes[0].set_title('Model Accuracy')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Accuracy')
        axes[0].legend()
        axes[0].grid(True)
        
        # Plot loss
        axes[1].plot(self.history.history['loss'], label='Train Loss')
        axes[1].plot(self.history.history['val_loss'], label='Val Loss')
        axes[1].set_title('Model Loss')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Loss')
        axes[1].legend()
        axes[1].grid(True)
        
        plt.tight_layout()
        
        plot_path = os.path.join(config.MODELS_DIR, "training_history.png")
        plt.savefig(plot_path)
        print(f"Training history plot saved to: {plot_path}")
        plt.close()

def main():
    """Main training function"""
    trainer = ModelTrainer()
    
    try:
        trainer.setup()
        trainer.train()
        trainer.save_model()
        trainer.plot_training_history()
        
        print("\n" + "="*60)
        print("TRAINING COMPLETE!")
        print("="*60)
        
    except Exception as e:
        print(f"\nError during training: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

