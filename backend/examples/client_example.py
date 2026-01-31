"""
Example Client for Virtual Mouse API
Demonstrates how to use the REST API and WebSocket endpoints
"""

import asyncio
import aiohttp
import json
import websockets
from typing import Optional

class VirtualMouseClient:
    """Client for Virtual Mouse API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.token: Optional[str] = None
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def register(self, username: str, email: str, password: str) -> dict:
        """Register a new user"""
        url = f"{self.base_url}/api/v1/auth/register"
        data = {
            "username": username,
            "email": email,
            "password": password
        }
        
        async with self.session.post(url, json=data) as response:
            return await response.json()
    
    async def login(self, username: str, password: str) -> dict:
        """Login and get access token"""
        url = f"{self.base_url}/api/v1/auth/login"
        params = {"username": username, "password": password}
        
        async with self.session.post(url, params=params) as response:
            result = await response.json()
            if "access_token" in result:
                self.token = result["access_token"]
            return result
    
    def get_headers(self) -> dict:
        """Get authorization headers"""
        if not self.token:
            return {}
        return {"Authorization": f"Bearer {self.token}"}
    
    async def process_gesture(self, gesture_id: int, confidence: float, landmarks: list = None) -> dict:
        """Process a gesture"""
        url = f"{self.base_url}/api/v1/gestures/process"
        data = {
            "gesture_id": gesture_id,
            "confidence": confidence,
            "landmarks": landmarks
        }
        
        async with self.session.post(url, json=data, headers=self.get_headers()) as response:
            return await response.json()
    
    async def execute_cursor_command(self, action: str, x: float = None, y: float = None) -> dict:
        """Execute a cursor command"""
        url = f"{self.base_url}/api/v1/cursor/command"
        data = {"action": action}
        if x is not None:
            data["x"] = x
        if y is not None:
            data["y"] = y
        
        async with self.session.post(url, json=data, headers=self.get_headers()) as response:
            return await response.json()
    
    async def get_gesture_logs(self, limit: int = 100) -> list:
        """Get gesture logs"""
        url = f"{self.base_url}/api/v1/gestures/logs"
        params = {"limit": limit}
        
        async with self.session.get(url, params=params, headers=self.get_headers()) as response:
            return await response.json()
    
    async def get_config(self) -> dict:
        """Get system configuration"""
        url = f"{self.base_url}/api/v1/config/"
        
        async with self.session.get(url, headers=self.get_headers()) as response:
            return await response.json()
    
    async def gesture_websocket(self, callback):
        """Connect to gesture WebSocket"""
        ws_url = self.base_url.replace("http", "ws") + "/api/v1/gestures/ws"
        
        async with websockets.connect(ws_url) as websocket:
            print("Connected to gesture WebSocket")
            
            while True:
                # Send gesture data
                gesture_data = {
                    "gesture_id": 1,
                    "confidence": 0.95,
                    "landmarks": [0.1, 0.2, 0.3] * 21  # Example landmarks
                }
                await websocket.send(json.dumps(gesture_data))
                
                # Receive response
                response = await websocket.recv()
                result = json.loads(response)
                await callback(result)
                
                await asyncio.sleep(0.1)
    
    async def cursor_websocket(self, callback):
        """Connect to cursor WebSocket"""
        ws_url = self.base_url.replace("http", "ws") + "/api/v1/cursor/ws"
        
        async with websockets.connect(ws_url) as websocket:
            print("Connected to cursor WebSocket")
            
            while True:
                # Send cursor command
                command = {
                    "action": "move",
                    "x": 100,
                    "y": 200
                }
                await websocket.send(json.dumps(command))
                
                # Receive response
                response = await websocket.recv()
                result = json.loads(response)
                await callback(result)
                
                await asyncio.sleep(0.1)

async def example_usage():
    """Example usage of the client"""
    async with VirtualMouseClient() as client:
        # Register
        print("Registering user...")
        register_result = await client.register(
            username="testuser",
            email="test@example.com",
            password="password123"
        )
        print(f"Register result: {register_result}")
        
        # Login
        print("\nLogging in...")
        login_result = await client.login("testuser", "password123")
        print(f"Login result: {login_result}")
        
        # Process gesture
        print("\nProcessing gesture...")
        gesture_result = await client.process_gesture(
            gesture_id=1,
            confidence=0.95
        )
        print(f"Gesture result: {gesture_result}")
        
        # Execute cursor command
        print("\nExecuting cursor command...")
        cursor_result = await client.execute_cursor_command("move", x=100, y=200)
        print(f"Cursor result: {cursor_result}")
        
        # Get config
        print("\nGetting configuration...")
        config = await client.get_config()
        print(f"Config: {config}")

if __name__ == "__main__":
    print("Virtual Mouse API Client Example")
    print("=" * 50)
    asyncio.run(example_usage())

