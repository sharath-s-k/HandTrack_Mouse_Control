# Usage Guide

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### 2. Data Collection

Collect hand gesture data using your webcam:

```bash
python src/data_collection.py
```

**Instructions:**
- Press number keys (0-6) to select gesture class
- Press SPACE to capture an image
- Press 's' to save the current session
- Press 'q' to quit

**Recommended:** Collect at least 200 images per gesture class for good model performance.

### 3. Training

Train the gesture classification model:

```bash
python src/train.py
```

This will:
- Load and preprocess collected data
- Split data into train/validation/test sets
- Train the CNN model
- Save the best model to `models/gesture_model.h5`
- Generate training history plots

### 4. Evaluation

Evaluate model performance:

```bash
python src/evaluate.py
```

This will:
- Load the trained model
- Evaluate on test set
- Display accuracy metrics
- Generate confusion matrix
- Measure inference speed (FPS)

### 5. Real-time Inference

Run real-time gesture recognition:

```bash
# Recognition only
python src/inference.py

# With mouse control enabled
python src/inference.py --control
```

## Gesture Classes

| ID | Gesture Name | Description | Action |
|----|--------------|-------------|--------|
| 0 | idle | No gesture | No action |
| 1 | point | Index finger extended | Move cursor |
| 2 | click | Index finger up | Left click |
| 3 | right_click | Middle finger up | Right click |
| 4 | scroll_up | Thumb up | Scroll up |
| 5 | scroll_down | Thumb down | Scroll down |
| 6 | drag | Fist | Drag and drop |

## Configuration

Edit `config.py` to customize:

- **Model parameters**: Learning rate, batch size, epochs
- **Data collection**: Images per gesture, capture delay
- **Inference**: FPS target, confidence threshold
- **Mouse control**: Smoothing, scroll sensitivity, click duration

## Troubleshooting

### Camera not detected
- Check camera index in `config.py` (default: 0)
- Ensure camera is not being used by another application

### Low accuracy
- Collect more training data (aim for 200+ samples per class)
- Ensure good lighting and clear hand visibility
- Try adjusting confidence thresholds in `config.py`

### Low FPS
- Reduce camera resolution
- Close other applications
- Use GPU acceleration (if available)
- Adjust `INFERENCE_FPS_TARGET` in `config.py`

### Model not found
- Ensure you've trained the model first using `train.py`
- Check that `models/gesture_model.h5` exists

## Advanced Usage

### Custom Gesture Classes

1. Update `NUM_GESTURES` in `config.py`
2. Add gesture names to `GESTURE_NAMES` dictionary
3. Update `gesture_mapper.py` to add action mappings
4. Collect new data and retrain

### Model Architecture

See `MODEL_ARCHITECTURE.md` for detailed architecture information.

### Batch Processing

Process multiple images:

```python
from src.preprocessing import DataPreprocessor
from src.model import create_gesture_model
import tensorflow as tf

# Load model
model = tf.keras.models.load_model('models/gesture_model.h5')
preprocessor = DataPreprocessor()
preprocessor.load_preprocessor('models/preprocessor.pkl')

# Process landmarks
landmarks = [...]  # Your landmark data
preprocessed = preprocessor.preprocess_single(landmarks)
prediction = model.predict(np.array([preprocessed]))
gesture_id = np.argmax(prediction[0])
```

## Performance Tips

1. **Data Quality**: Ensure consistent lighting and hand positioning during collection
2. **Data Quantity**: More data = better accuracy (aim for balanced classes)
3. **Preprocessing**: Normalization helps with different hand sizes
4. **Regularization**: Dropout prevents overfitting
5. **Early Stopping**: Prevents overtraining

## File Structure

```
virtual_mouse/
├── config.py              # Configuration
├── src/
│   ├── data_collection.py # Data collection script
│   ├── preprocessing.py  # Data preprocessing
│   ├── model.py          # Model definition
│   ├── dataset_loader.py # Dataset utilities
│   ├── train.py          # Training script
│   ├── evaluate.py       # Evaluation script
│   ├── inference.py      # Real-time inference
│   └── gesture_mapper.py # Gesture-to-action mapping
├── data/                 # Collected data
├── models/               # Trained models
└── requirements.txt      # Dependencies
```

