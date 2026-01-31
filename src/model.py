"""
CNN-based Gesture Classification Model
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import os
import sys

# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

import config

def create_gesture_model(input_size=63, num_classes=7):
    """
    Create CNN-based gesture classification model
    
    Architecture:
    - Input: 63-dimensional landmark vector (21 landmarks × 3 coordinates)
    - Dense layers with dropout for regularization
    - Output: 7 gesture classes
    
    Args:
        input_size: Size of input feature vector (default: 63)
        num_classes: Number of gesture classes (default: 7)
    
    Returns:
        Compiled Keras model
    """
    
    model = keras.Sequential([
        # Input layer
        layers.Input(shape=(input_size,), name='landmarks_input'),
        
        # First dense block
        layers.Dense(128, activation='relu', name='dense_1'),
        layers.BatchNormalization(name='bn_1'),
        layers.Dropout(0.3, name='dropout_1'),
        
        # Second dense block
        layers.Dense(64, activation='relu', name='dense_2'),
        layers.BatchNormalization(name='bn_2'),
        layers.Dropout(0.3, name='dropout_2'),
        
        # Third dense block
        layers.Dense(32, activation='relu', name='dense_3'),
        layers.BatchNormalization(name='bn_3'),
        layers.Dropout(0.2, name='dropout_3'),
        
        # Output layer
        layers.Dense(num_classes, activation='softmax', name='gesture_output')
    ])
    
    # Compile model
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=config.LEARNING_RATE),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model

def create_deeper_model(input_size=63, num_classes=7):
    """
    Alternative deeper model architecture for better accuracy
    """
    model = keras.Sequential([
        layers.Input(shape=(input_size,), name='landmarks_input'),
        
        layers.Dense(256, activation='relu', name='dense_1'),
        layers.BatchNormalization(name='bn_1'),
        layers.Dropout(0.4, name='dropout_1'),
        
        layers.Dense(128, activation='relu', name='dense_2'),
        layers.BatchNormalization(name='bn_2'),
        layers.Dropout(0.3, name='dropout_2'),
        
        layers.Dense(64, activation='relu', name='dense_3'),
        layers.BatchNormalization(name='bn_3'),
        layers.Dropout(0.3, name='dropout_3'),
        
        layers.Dense(32, activation='relu', name='dense_4'),
        layers.BatchNormalization(name='bn_4'),
        layers.Dropout(0.2, name='dropout_4'),
        
        layers.Dense(num_classes, activation='softmax', name='gesture_output')
    ])
    
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=config.LEARNING_RATE),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model

def print_model_summary(model):
    """Print model architecture summary"""
    model.summary()
    
    # Visual representation
    print("\n" + "="*60)
    print("MODEL ARCHITECTURE")
    print("="*60)
    print("Input: 63-dimensional landmark vector")
    print("  └─ 21 hand landmarks × 3 coordinates (x, y, z)")
    print()
    for i, layer in enumerate(model.layers):
        if 'dense' in layer.name:
            print(f"Layer {i+1}: {layer.name}")
            print(f"  └─ Units: {layer.units if hasattr(layer, 'units') else 'N/A'}")
            print(f"  └─ Activation: {layer.activation.__name__ if hasattr(layer.activation, '__name__') else layer.activation}")
        elif 'dropout' in layer.name:
            print(f"Layer {i+1}: {layer.name}")
            print(f"  └─ Rate: {layer.rate}")
    print()
    print("Output: 7 gesture classes (softmax)")
    print("="*60)

if __name__ == "__main__":
    # Test model creation
    model = create_gesture_model()
    print_model_summary(model)
    
    # Test with dummy data
    dummy_input = tf.random.normal((1, 63))
    output = model(dummy_input)
    print(f"\nTest output shape: {output.shape}")
    print(f"Test output: {output.numpy()}")

