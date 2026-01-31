"""
Evaluation Script
Evaluates model performance with detailed metrics
"""

import tensorflow as tf
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from src.model import create_gesture_model
from src.dataset_loader import GestureDataset
from src.preprocessing import DataPreprocessor
import config

class ModelEvaluator:
    def __init__(self, model_path=None, preprocessor_path=None):
        if model_path is None:
            model_path = config.FINAL_MODEL_PATH
        if preprocessor_path is None:
            preprocessor_path = os.path.join(config.MODELS_DIR, "preprocessor.pkl")
        
        self.model_path = model_path
        self.preprocessor_path = preprocessor_path
        self.model = None
        self.preprocessor = None
        self.dataset = None
    
    def load_model(self):
        """Load trained model and preprocessor"""
        print("="*60)
        print("LOADING MODEL")
        print("="*60)
        
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model not found at {self.model_path}")
        
        self.model = tf.keras.models.load_model(self.model_path)
        print(f"Model loaded from: {self.model_path}")
        
        self.preprocessor = DataPreprocessor()
        if os.path.exists(self.preprocessor_path):
            self.preprocessor.load_preprocessor(self.preprocessor_path)
            print(f"Preprocessor loaded from: {self.preprocessor_path}")
        else:
            print("Warning: Preprocessor not found. Using default.")
    
    def load_dataset(self):
        """Load test dataset"""
        print("\nLoading dataset...")
        self.dataset = GestureDataset(preprocessor=self.preprocessor)
        self.dataset.load_and_split()
    
    def evaluate(self):
        """Evaluate model on test set"""
        if self.model is None:
            self.load_model()
        
        if self.dataset is None:
            self.load_dataset()
        
        print("\n" + "="*60)
        print("EVALUATING MODEL")
        print("="*60)
        
        X_test, y_test = self.dataset.get_test_data()
        
        # Predictions
        y_pred_proba = self.model.predict(X_test, verbose=0)
        y_pred = np.argmax(y_pred_proba, axis=1)
        
        # Calculate metrics
        test_loss, test_accuracy = self.model.evaluate(X_test, y_test, verbose=0)
        
        print(f"\nTest Loss: {test_loss:.4f}")
        print(f"Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
        
        # Classification report
        print("\n" + "="*60)
        print("CLASSIFICATION REPORT")
        print("="*60)
        target_names = [config.GESTURE_NAMES[i] for i in range(config.NUM_GESTURES)]
        report = classification_report(
            y_test, y_pred,
            target_names=target_names,
            digits=4
        )
        print(report)
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        self.plot_confusion_matrix(cm, target_names)
        
        # Per-class accuracy
        print("\n" + "="*60)
        print("PER-CLASS ACCURACY")
        print("="*60)
        for i, gesture_name in enumerate(target_names):
            class_mask = y_test == i
            if np.sum(class_mask) > 0:
                class_accuracy = np.sum((y_test == i) & (y_pred == i)) / np.sum(class_mask)
                print(f"{gesture_name:15s}: {class_accuracy*100:6.2f}%")
        
        return {
            'test_loss': test_loss,
            'test_accuracy': test_accuracy,
            'y_true': y_test,
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba,
            'confusion_matrix': cm
        }
    
    def plot_confusion_matrix(self, cm, class_names):
        """Plot confusion matrix"""
        plt.figure(figsize=(10, 8))
        sns.heatmap(
            cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=class_names,
            yticklabels=class_names
        )
        plt.title('Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        
        cm_path = os.path.join(config.MODELS_DIR, "confusion_matrix.png")
        plt.savefig(cm_path)
        print(f"\nConfusion matrix saved to: {cm_path}")
        plt.close()
    
    def evaluate_inference_speed(self, num_iterations=100):
        """Evaluate inference speed (FPS)"""
        if self.model is None:
            self.load_model()
        
        if self.dataset is None:
            self.load_dataset()
        
        print("\n" + "="*60)
        print("INFERENCE SPEED EVALUATION")
        print("="*60)
        
        X_test, _ = self.dataset.get_test_data()
        
        # Warmup
        _ = self.model.predict(X_test[:10], verbose=0)
        
        # Time inference
        import time
        start_time = time.time()
        
        for _ in range(num_iterations):
            _ = self.model.predict(X_test[:1], verbose=0)
        
        end_time = time.time()
        avg_time = (end_time - start_time) / num_iterations
        fps = 1.0 / avg_time
        
        print(f"\nAverage inference time: {avg_time*1000:.2f} ms")
        print(f"Estimated FPS: {fps:.2f}")
        print(f"Target FPS: {config.INFERENCE_FPS_TARGET}")
        
        if fps >= config.INFERENCE_FPS_TARGET:
            print("✓ FPS target met!")
        else:
            print("⚠ FPS below target. Consider optimization.")

def main():
    """Main evaluation function"""
    evaluator = ModelEvaluator()
    
    try:
        results = evaluator.evaluate()
        evaluator.evaluate_inference_speed()
        
        print("\n" + "="*60)
        print("EVALUATION COMPLETE!")
        print("="*60)
        
    except Exception as e:
        print(f"\nError during evaluation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

