# System Overview

## Complete AI System Architecture

This document provides a comprehensive overview of the Virtual Mouse Hand Gesture Recognition system.

## System Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                    DATA COLLECTION PHASE                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌──────────────────────────────────────┐
        │  Webcam Capture (OpenCV)                │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Hand Detection (MediaPipe)           │
        │  - Detects hand in frame              │
        │  - Extracts 21 landmarks              │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Landmark Extraction                 │
        │  - 21 points × 3 coords = 63 features│
        │  - Saved as JSON + Image              │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Data Storage                         │
        │  - Raw images (data/raw/)             │
        │  - Landmarks (data/landmarks/)        │
        │  - Session metadata (JSON)            │
        └───────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    PREPROCESSING PHASE                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌──────────────────────────────────────┐
        │  Data Loading                         │
        │  - Load all session JSON files        │
        │  - Extract landmarks and labels       │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Normalization                        │
        │  - Normalize relative to wrist        │
        │  - Scale to unit cube                 │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Feature Scaling                     │
        │  - StandardScaler (fit on train)     │
        │  - Transform all splits               │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Data Splitting                      │
        │  - Train: 70%                        │
        │  - Validation: 20%                    │
        │  - Test: 10%                          │
        └───────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    TRAINING PHASE                               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌──────────────────────────────────────┐
        │  Model Architecture                  │
        │  - Input: 63 features                │
        │  - Hidden: 128 → 64 → 32             │
        │  - Output: 7 classes                │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Training                            │
        │  - Optimizer: Adam (LR=0.001)         │
        │  - Loss: Sparse Categorical CE       │
        │  - Batch size: 32                    │
        │  - Epochs: 50 (early stopping)      │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Callbacks                           │
        │  - Early stopping                    │
        │  - Model checkpoint                  │
        │  - LR reduction                      │
        │  - CSV logger                        │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Model Saving                        │
        │  - Best model (checkpoint)            │
        │  - Final model (gesture_model.h5)    │
        │  - Preprocessor (preprocessor.pkl)   │
        └───────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    INFERENCE PHASE                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌──────────────────────────────────────┐
        │  Real-time Capture                   │
        │  - Webcam feed (OpenCV)              │
        │  - Frame processing                   │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Hand Detection (MediaPipe)           │
        │  - Detect hand in current frame       │
        │  - Extract landmarks                  │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Preprocessing                       │
        │  - Normalize landmarks                │
        │  - Apply scaler transformation        │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Model Inference                     │
        │  - Forward pass through CNN          │
        │  - Get class probabilities           │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Prediction Smoothing                 │
        │  - Temporal smoothing (5 frames)     │
        │  - Majority voting with confidence    │
        └──────────────┬─────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────────┐
        │  Gesture-to-Action Mapping            │
        │  - Map gesture ID to mouse action     │
        │  - Execute action (PyAutoGUI)         │
        └───────────────────────────────────────┘
```

## Component Details

### 1. Data Collection (`src/data_collection.py`)
- **Purpose**: Interactive tool for collecting labeled gesture data
- **Features**:
  - Real-time hand detection visualization
  - Keyboard controls for gesture selection
  - Automatic landmark extraction
  - Session-based data saving
- **Output**: Images + JSON landmark files

### 2. Preprocessing (`src/preprocessing.py`)
- **Purpose**: Prepare data for training
- **Steps**:
  1. Load all collected data
  2. Normalize landmarks (relative to wrist)
  3. Apply StandardScaler
  4. Optional augmentation
- **Output**: Normalized feature vectors

### 3. Model (`src/model.py`)
- **Purpose**: Define CNN architecture
- **Architecture**:
  - Input: 63 features
  - 3 dense blocks with batch norm and dropout
  - Output: 7 classes (softmax)
- **Parameters**: ~15,000 trainable parameters

### 4. Dataset Loader (`src/dataset_loader.py`)
- **Purpose**: Load and split data
- **Features**:
  - Train/validation/test splitting
  - Stratified splitting (balanced classes)
  - Class weight calculation
- **Output**: Separate datasets for each split

### 5. Training (`src/train.py`)
- **Purpose**: Train the gesture classification model
- **Features**:
  - Automatic data loading
  - Callbacks (early stopping, checkpointing)
  - Training history visualization
  - Model and preprocessor saving
- **Output**: Trained model + training plots

### 6. Evaluation (`src/evaluate.py`)
- **Purpose**: Evaluate model performance
- **Metrics**:
  - Accuracy and loss
  - Classification report (precision, recall, F1)
  - Confusion matrix
  - Per-class accuracy
  - Inference speed (FPS)
- **Output**: Metrics + visualization plots

### 7. Inference (`src/inference.py`)
- **Purpose**: Real-time gesture recognition
- **Features**:
  - Real-time webcam processing
  - FPS tracking and display
  - Prediction smoothing
  - Optional mouse control integration
- **Performance**: 30+ FPS on standard hardware

### 8. Gesture Mapper (`src/gesture_mapper.py`)
- **Purpose**: Map gestures to mouse actions
- **Actions**:
  - Point → Move cursor
  - Click → Left click
  - Right click → Right click
  - Scroll up/down → Mouse scroll
  - Drag → Drag and drop
- **Features**:
  - Cursor smoothing
  - Click hold detection
  - Smooth transitions

## Data Flow

### Training Flow
```
Raw Data → Preprocessing → Train/Val/Test Split → Model Training → Saved Model
```

### Inference Flow
```
Webcam → Hand Detection → Landmark Extraction → Preprocessing → 
Model Inference → Prediction Smoothing → Action Mapping → Mouse Control
```

## Performance Optimization

### FPS Optimization Techniques
1. **Efficient preprocessing**: Minimal operations per frame
2. **Model optimization**: Lightweight architecture
3. **Batch processing**: Process multiple predictions efficiently
4. **Temporal smoothing**: Reduces jitter without heavy computation

### Accuracy Optimization
1. **Data quality**: Consistent lighting and positioning
2. **Data quantity**: Sufficient samples per class (200+)
3. **Regularization**: Dropout and batch normalization
4. **Early stopping**: Prevents overfitting

## File Formats

### Data Files
- **Images**: JPG format in `data/raw/`
- **Landmarks**: JSON format in `data/landmarks/`
- **Sessions**: JSON format in `data/`

### Model Files
- **Model**: H5 format (TensorFlow/Keras)
- **Preprocessor**: PKL format (pickle)
- **Info**: JSON format (metadata)

## Configuration

All configuration is centralized in `config.py`:
- Dataset parameters
- Model hyperparameters
- Training settings
- Inference settings
- Mouse control parameters

## Extensibility

The system is designed to be easily extensible:

1. **Add new gestures**: Update `config.py` and `gesture_mapper.py`
2. **Change model architecture**: Modify `src/model.py`
3. **Custom preprocessing**: Extend `src/preprocessing.py`
4. **New actions**: Add to `src/gesture_mapper.py`

## System Requirements

- **Python**: 3.8+
- **Camera**: Webcam with OpenCV support
- **RAM**: 4GB+ recommended
- **GPU**: Optional (CPU works fine)
- **OS**: Windows, Linux, macOS

## Workflow Summary

1. **Setup**: Install dependencies (`pip install -r requirements.txt`)
2. **Collect**: Gather gesture data (`python src/data_collection.py`)
3. **Train**: Train the model (`python src/train.py`)
4. **Evaluate**: Check performance (`python src/evaluate.py`)
5. **Deploy**: Run real-time inference (`python src/inference.py --control`)

