"""
Configuration file for Virtual Mouse project
"""

import os

# Project paths
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")
LANDMARKS_DIR = os.path.join(DATA_DIR, "landmarks")
MODELS_DIR = os.path.join(PROJECT_ROOT, "models")

# Create directories if they don't exist
for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, LANDMARKS_DIR, MODELS_DIR]:
    os.makedirs(dir_path, exist_ok=True)

# Dataset configuration
NUM_GESTURES = 7
GESTURE_NAMES = {
    0: "idle",
    1: "point",
    2: "click",
    3: "right_click",
    4: "scroll_up",
    5: "scroll_down",
    6: "drag"
}

# MediaPipe configuration
HAND_DETECTION_CONFIDENCE = 0.7
HAND_TRACKING_CONFIDENCE = 0.5

# Model configuration
INPUT_SIZE = 63  # 21 landmarks × 3 coordinates (x, y, z)
BATCH_SIZE = 32
EPOCHS = 50
LEARNING_RATE = 0.001
VALIDATION_SPLIT = 0.2
TEST_SPLIT = 0.1

# Training configuration
EARLY_STOPPING_PATIENCE = 10
MODEL_CHECKPOINT_PATH = os.path.join(MODELS_DIR, "best_model.h5")
FINAL_MODEL_PATH = os.path.join(MODELS_DIR, "gesture_model.h5")

# Data collection configuration
COLLECTION_IMAGES_PER_GESTURE = 200
COLLECTION_DELAY = 0.1  # seconds between captures

# Inference configuration
INFERENCE_FPS_TARGET = 30
CAMERA_INDEX = 0
INFERENCE_CONFIDENCE_THRESHOLD = 0.7

# Mouse control configuration
MOUSE_SMOOTHING = 0.7  # Smoothing factor for cursor movement
SCROLL_SENSITIVITY = 3  # Pixels per scroll gesture
CLICK_HOLD_DURATION = 0.3  # seconds to hold gesture for click

