"""
AI Service Client
Client for communicating with the AI model service
"""

import aiohttp
import logging
from typing import Optional, Dict, List
import asyncio
from config import settings

logger = logging.getLogger(__name__)

class AIServiceClient:
    """Client for AI model service"""
    
    def __init__(self, base_url: str = "http://localhost:8001"):
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None
        self.retry_count = 3
        self.retry_delay = 0.1
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close(self):
        """Close the session"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def predict(
        self, 
        landmarks: List[float],
        retry: bool = True
    ) -> Optional[Dict]:
        """
        Predict gesture from landmarks
        
        Args:
            landmarks: List of 63 landmark coordinates
            retry: Whether to retry on failure
        
        Returns:
            Prediction result or None
        """
        session = await self._get_session()
        url = f"{self.base_url}/predict"
        
        payload = {
            "landmarks": landmarks,
            "timestamp": None
        }
        
        for attempt in range(self.retry_count if retry else 1):
            try:
                async with session.post(
                    url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=1.0)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result
                    else:
                        error_text = await response.text()
                        logger.warning(
                            f"AI service returned status {response.status}: {error_text}"
                        )
                        
            except asyncio.TimeoutError:
                logger.warning(f"AI service timeout (attempt {attempt + 1})")
                if attempt < self.retry_count - 1:
                    await asyncio.sleep(self.retry_delay * (attempt + 1))
                    
            except Exception as e:
                logger.error(f"Error calling AI service: {e}", exc_info=True)
                if attempt < self.retry_count - 1:
                    await asyncio.sleep(self.retry_delay * (attempt + 1))
        
        return None
    
    async def health_check(self) -> bool:
        """Check if AI service is healthy"""
        try:
            session = await self._get_session()
            url = f"{self.base_url}/health"
            
            async with session.get(
                url,
                timeout=aiohttp.ClientTimeout(total=1.0)
            ) as response:
                return response.status == 200
                
        except Exception as e:
            logger.error(f"AI service health check failed: {e}")
            return False
    
    async def process_frame(self, frame) -> Dict:
        """
        Process a frame image and return gesture prediction with landmarks
        
        Args:
            frame: numpy array representing the image
        
        Returns:
            Dictionary with gesture_id, confidence, and landmarks
        """
        try:
            session = await self._get_session()
            url = f"{self.base_url}/process_frame"
            
            # Convert numpy array to bytes for transmission
            import base64
            from PIL import Image
            import io
            
            # Convert numpy array to PIL Image
            image = Image.fromarray(frame)
            
            # Convert to base64
            buffered = io.BytesIO()
            image.save(buffered, format="JPEG")
            image_base64 = base64.b64encode(buffered.getvalue()).decode()
            
            payload = {
                "image": image_base64,
                "format": "base64"
            }
            
            async with session.post(
                url,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=2.0)
            ) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    logger.warning(f"AI service returned status {response.status}: {error_text}")
                    return {
                        "gesture_id": 0,
                        "confidence": 0.0,
                        "landmarks": None
                    }
                    
        except Exception as e:
            logger.error(f"Error processing frame with AI service: {e}", exc_info=True)
            return {
                "gesture_id": 0,
                "confidence": 0.0,
                "landmarks": None
            }
    
    async def get_stats(self) -> Optional[Dict]:
        """Get AI service statistics"""
        try:
            session = await self._get_session()
            url = f"{self.base_url}/stats"
            
            async with session.get(
                url,
                timeout=aiohttp.ClientTimeout(total=1.0)
            ) as response:
                if response.status == 200:
                    return await response.json()
                    
        except Exception as e:
            logger.error(f"Error getting AI service stats: {e}")
        
        return None

# Global AI service client instance
_ai_client: Optional[AIServiceClient] = None

def get_ai_client() -> AIServiceClient:
    """Get or create AI service client"""
    global _ai_client
    if _ai_client is None:
        _ai_client = AIServiceClient()
    return _ai_client
