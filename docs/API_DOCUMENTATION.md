# API Documentation

Complete API reference for Virtual Mouse Hand Gesture Recognition system.

## Base URLs

- **Backend API**: `http://localhost:8000/api/v1`
- **AI Service**: `http://localhost:8001`
- **WebSocket**: `ws://localhost:8000/api/v1`

## Authentication

Most endpoints require JWT authentication. Include token in header:

```
Authorization: Bearer <token>
```

Get token via `/auth/login` endpoint.

## API Endpoints

### Authentication

#### POST /auth/register

Register a new user.

**Request:**
```json
{
  "username": "string",
  "email": "string",
  "password": "string",
  "full_name": "string (optional)"
}
```

**Response:** `201 Created`
```json
{
  "id": "string",
  "username": "string",
  "email": "string",
  "full_name": "string",
  "is_active": true,
  "is_admin": false,
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### POST /auth/login

Login and get access token.

**Parameters:**
- `username` (query): Username
- `password` (query): Password

**Response:** `200 OK`
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### GET /auth/me

Get current user information.

**Headers:**
- `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "id": "string",
  "username": "string",
  "email": "string",
  "full_name": "string",
  "is_active": true,
  "is_admin": false
}
```

#### POST /auth/logout

Logout current user.

**Headers:**
- `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "message": "Logged out successfully"
}
```

### Gestures

#### POST /gestures/process

Process gesture data with AI integration.

**Headers:**
- `Authorization: Bearer <token>` (optional)

**Request:**
```json
{
  "gesture_id": 1,
  "confidence": 0.95,
  "landmarks": [0.1, 0.2, 0.3, ...],  // 63 values
  "timestamp": "2024-01-01T12:00:00Z"
}
```

**Response:** `200 OK`
```json
{
  "gesture_id": 1,
  "gesture_name": "point",
  "confidence": 0.95,
  "action": {
    "action": "move"
  },
  "timestamp": "2024-01-01T12:00:00.015Z"
}
```

#### GET /gestures/logs

Get gesture logs for current user.

**Headers:**
- `Authorization: Bearer <token>`

**Query Parameters:**
- `limit` (default: 100)
- `skip` (default: 0)

**Response:** `200 OK`
```json
[
  {
    "id": "string",
    "user_id": "string",
    "session_id": "string",
    "gesture_id": 1,
    "gesture_name": "point",
    "confidence": 0.95,
    "timestamp": "2024-01-01T12:00:00Z"
  }
]
```

### Cursor Control

#### POST /cursor/command

Execute cursor command.

**Headers:**
- `Authorization: Bearer <token>` (optional)

**Request:**
```json
{
  "action": "move",
  "x": 100,
  "y": 200,
  "scroll_amount": 3,
  "button": "left"
}
```

**Actions:**
- `move`: Move cursor (requires x, y)
- `click`: Left click (optional x, y)
- `right_click`: Right click (optional x, y)
- `scroll`: Scroll (requires scroll_amount)
- `drag`: Drag and drop (requires x, y)

**Response:** `200 OK`
```json
{
  "status": "success",
  "action": "move",
  "x": 100,
  "y": 200
}
```

### Sessions

#### POST /sessions/create

Create a new session.

**Headers:**
- `Authorization: Bearer <token>`

**Query Parameters:**
- `expires_in_minutes` (default: 60)

**Response:** `201 Created`
```json
{
  "id": "string",
  "session_id": "string",
  "user_id": "string",
  "created_at": "2024-01-01T12:00:00Z",
  "last_activity": "2024-01-01T12:00:00Z",
  "expires_at": "2024-01-01T13:00:00Z",
  "metadata": {}
}
```

#### GET /sessions/

Get all sessions for current user.

**Headers:**
- `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
[
  {
    "id": "string",
    "session_id": "string",
    "user_id": "string",
    "created_at": "2024-01-01T12:00:00Z",
    "expires_at": "2024-01-01T13:00:00Z"
  }
]
```

#### GET /sessions/{session_id}

Get session by ID.

**Headers:**
- `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "id": "string",
  "session_id": "string",
  "user_id": "string",
  "created_at": "2024-01-01T12:00:00Z",
  "expires_at": "2024-01-01T13:00:00Z"
}
```

#### DELETE /sessions/{session_id}

Delete a session.

**Headers:**
- `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "deleted": true,
  "session_id": "string"
}
```

### Configuration

#### GET /config/

Get system configuration (authenticated).

**Headers:**
- `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "mouse_smoothing": 0.7,
  "scroll_sensitivity": 3,
  "click_hold_duration": 0.3,
  "gesture_confidence_threshold": 0.7,
  "prediction_history_size": 5
}
```

#### GET /config/public

Get public configuration (no auth required).

**Response:** `200 OK`
```json
{
  "gesture_names": {
    "0": "idle",
    "1": "point",
    "2": "click",
    "3": "right_click",
    "4": "scroll_up",
    "5": "scroll_down",
    "6": "drag"
  },
  "screen_size": {
    "width": 1920,
    "height": 1080
  }
}
```

### AI Service

#### GET /ai/health

Check AI service health.

**Headers:**
- `Authorization: Bearer <token>` (optional)

**Response:** `200 OK`
```json
{
  "status": "healthy",
  "service": "ai-model-service"
}
```

#### GET /ai/stats

Get AI service statistics.

**Headers:**
- `Authorization: Bearer <token>` (optional)

**Response:** `200 OK`
```json
{
  "is_loaded": true,
  "avg_inference_time_ms": 9.2,
  "min_inference_time_ms": 7.1,
  "max_inference_time_ms": 12.5,
  "total_predictions": 1234
}
```

### Users

#### GET /users/me

Get current user profile.

**Headers:**
- `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "id": "string",
  "username": "string",
  "email": "string",
  "full_name": "string",
  "is_active": true,
  "is_admin": false
}
```

#### PUT /users/me

Update current user profile.

**Headers:**
- `Authorization: Bearer <token>`

**Request:**
```json
{
  "email": "newemail@example.com",
  "full_name": "New Name",
  "password": "newpassword"  // Optional
}
```

**Response:** `200 OK`
```json
{
  "id": "string",
  "username": "string",
  "email": "newemail@example.com",
  "full_name": "New Name"
}
```

## WebSocket Endpoints

### Gesture WebSocket

**URL:** `ws://localhost:8000/api/v1/gestures/ws`

#### Client → Server

```json
{
  "landmarks": [0.1, 0.2, 0.3, ...],  // 63 values
  "user_id": "string",  // Optional
  "session_id": "string",  // Optional
  "timestamp": "2024-01-01T12:00:00Z"  // Optional
}
```

#### Server → Client

```json
{
  "gesture_id": 1,
  "gesture_name": "point",
  "confidence": 0.95,
  "action": {
    "action": "move"
  },
  "processing_time_ms": 15.2,
  "ai_inference_time_ms": 8.5,
  "timestamp": "2024-01-01T12:00:00.015Z"
}
```

### Cursor WebSocket

**URL:** `ws://localhost:8000/api/v1/cursor/ws`

#### Client → Server

```json
{
  "action": "move",
  "x": 100,
  "y": 200
}
```

#### Server → Client

```json
{
  "status": "success",
  "action": "move",
  "x": 100,
  "y": 200
}
```

## AI Service API

### POST /predict

Predict gesture from landmarks.

**Request:**
```json
{
  "landmarks": [0.1, 0.2, 0.3, ...],  // 63 values
  "timestamp": 1234567890.123  // Optional
}
```

**Response:** `200 OK`
```json
{
  "gesture_id": 1,
  "confidence": 0.95,
  "probabilities": [0.01, 0.95, 0.02, ...],
  "inference_time_ms": 8.5,
  "avg_inference_time_ms": 9.2
}
```

### GET /health

Health check.

**Response:** `200 OK`
```json
{
  "status": "healthy",
  "service": "ai-model-service"
}
```

### GET /stats

Get service statistics.

**Response:** `200 OK`
```json
{
  "is_loaded": true,
  "model_path": "models/gesture_model.h5",
  "avg_inference_time_ms": 9.2,
  "total_predictions": 1234
}
```

## Error Responses

### Standard Error Format

```json
{
  "error": "Error message",
  "detail": "Additional details"
}
```

### HTTP Status Codes

- `200 OK` - Success
- `201 Created` - Resource created
- `400 Bad Request` - Invalid request
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error
- `503 Service Unavailable` - Service unavailable

### Error Examples

#### 400 Bad Request
```json
{
  "error": "Invalid landmarks",
  "detail": "Landmarks must contain exactly 63 values"
}
```

#### 401 Unauthorized
```json
{
  "error": "Authentication failed",
  "detail": "Invalid or expired token"
}
```

#### 404 Not Found
```json
{
  "error": "Resource not found",
  "detail": "User with ID 'xyz' not found"
}
```

## Rate Limiting

Currently no rate limiting implemented. Can be added using:
- Redis for rate limiting
- Middleware for request throttling
- Per-user limits

## Pagination

Endpoints returning lists support pagination:

```
GET /gestures/logs?limit=50&skip=0
```

- `limit`: Maximum items per page (default: 100)
- `skip`: Number of items to skip (default: 0)

## Filtering & Sorting

Some endpoints support filtering and sorting:

```
GET /gestures/logs?limit=50&skip=0&sort=timestamp&order=desc
```

## API Versioning

Current version: `v1`

Version included in URL: `/api/v1/...`

Future versions: `/api/v2/...`

## Interactive Documentation

- **Swagger UI**: `http://localhost:8000/api/docs`
- **ReDoc**: `http://localhost:8000/api/redoc`

## SDK Examples

### Python

```python
import requests

# Login
response = requests.post(
    "http://localhost:8000/api/v1/auth/login",
    params={"username": "user", "password": "pass"}
)
token = response.json()["access_token"]

# Process gesture
response = requests.post(
    "http://localhost:8000/api/v1/gestures/process",
    headers={"Authorization": f"Bearer {token}"},
    json={"gesture_id": 1, "confidence": 0.95}
)
```

### JavaScript

```javascript
// Login
const loginResponse = await fetch(
  'http://localhost:8000/api/v1/auth/login?username=user&password=pass',
  { method: 'POST' }
);
const { access_token } = await loginResponse.json();

// Process gesture
const response = await fetch('http://localhost:8000/api/v1/gestures/process', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${access_token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({ gesture_id: 1, confidence: 0.95 })
});
```

## WebSocket Examples

### JavaScript

```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/gestures/ws');

ws.onopen = () => {
  ws.send(JSON.stringify({
    landmarks: [0.1, 0.2, 0.3, ...],
    user_id: 'user123'
  }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log('Gesture:', result.gesture_name);
};
```

## Changelog

### v1.0.0 (Current)
- Initial API release
- Authentication endpoints
- Gesture processing
- Cursor control
- Session management
- WebSocket support

---

**For more details, see [integration/API_CONTRACTS.md](../integration/API_CONTRACTS.md)**

