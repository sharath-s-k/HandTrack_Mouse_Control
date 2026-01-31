"""
AI Model Service API Server
Standalone FastAPI server for model inference
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import logging
import base64
import io
from PIL import Image
import numpy as np
import mediapipe as mp

from model_service import get_model_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Model Service API",
    description="Gesture recognition model inference service",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Request models
class LandmarkRequest(BaseModel):
    landmarks: List[float]
    timestamp: Optional[float] = None

class FrameRequest(BaseModel):
    image: str  # base64 encoded image
    format: str = "base64"

class PredictionResponse(BaseModel):
    gesture_id: int
    confidence: float
    probabilities: List[float]
    inference_time_ms: float
    avg_inference_time_ms: float

class FrameResponse(BaseModel):
    gesture_id: int
    confidence: float
    landmarks: Optional[List[float]] = None
    gesture_name: Optional[str] = None

@app.on_event("startup")
async def startup_event():
    """Initialize model service on startup"""
    logger.info("Initializing AI Model Service...")
    service = get_model_service()
    if service.is_loaded:
        logger.info("AI Model Service ready")
    else:
        logger.warning("AI Model Service failed to load model")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    service = get_model_service()
    return {
        "status": "healthy" if service.is_loaded else "unhealthy",
        "service": "ai-model-service"
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: LandmarkRequest):
    """
    Predict gesture from landmarks
    
    Args:
        request: Landmark data (63 values)
    
    Returns:
        Prediction results
    """
    if len(request.landmarks) != 63:
        raise HTTPException(
            status_code=400,
            detail="Landmarks must contain exactly 63 values (21 points × 3 coordinates)"
        )
    
    service = get_model_service()
    result = service.predict(request.landmarks)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return PredictionResponse(**result)

@app.post("/process_frame", response_model=FrameResponse)
async def process_frame(request: FrameRequest):
    """
    Process a frame image and extract hand landmarks for gesture prediction
    
    Args:
        request: Image data in base64 format
    
    Returns:
        Gesture prediction with landmarks
    """
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(request.image)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        frame = np.array(image)
        
        # Extract hand landmarks using MediaPipe
        results = hands.process(frame)
        
        gesture_names = {
            0: "idle",
            1: "point",
            2: "scroll_up",
            3: "scroll_down",
            4: "click",
            5: "right_click",
            6: "grab"
        }
        
        if results.multi_hand_landmarks:
            # Extract landmarks from first hand
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = []
            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])
            
            # Predict gesture from landmarks
            service = get_model_service()
            prediction = service.predict(landmarks)
            
            gesture_id = prediction["gesture_id"]
            confidence = prediction["confidence"]
            
            return FrameResponse(
                gesture_id=gesture_id,
                confidence=confidence,
                landmarks=landmarks,
                gesture_name=gesture_names.get(gesture_id, "unknown")
            )
        else:
            # No hand detected - idle state
            return FrameResponse(
                gesture_id=0,
                confidence=0.0,
                landmarks=None,
                gesture_name="idle"
            )
            
    except Exception as e:
        logger.error(f"Error processing frame: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing frame: {str(e)}")


@app.get("/stats")
async def get_stats():
    """Get model service statistics"""
    service = get_model_service()
    return service.get_stats()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

