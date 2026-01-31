# API Contracts

Complete API contract documentation for Virtual Mouse system integration.

## AI Service API

### Base URL
```
http://localhost:8001
```

### Endpoints

#### POST /predict

Predict gesture from hand landmarks.

**Request:**
```json
{
  "landmarks": [0.1, 0.2, 0.3, ...],  // 63 float values (21 points × 3 coords)
  "timestamp": 1234567890.123  // Optional: Unix timestamp
}
```

**Response:**
```json
{
  "gesture_id": 1,
  "confidence": 0.95,
  "probabilities": [0.01, 0.95, 0.02, 0.01, 0.005, 0.003, 0.002],
  "inference_time_ms": 8.5,
  "avg_inference_time_ms": 9.2
}
```

**Error Response:**
```json
{
  "detail": "Landmarks must contain exactly 63 values"
}
```

#### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "ai-model-service"
}
```

#### GET /stats

Get model service statistics.

**Response:**
```json
{
  "is_loaded": true,
  "model_path": "models/gesture_model.h5",
  "preprocessor_path": "models/preprocessor.pkl",
  "avg_inference_time_ms": 9.2,
  "min_inference_time_ms": 7.1,
  "max_inference_time_ms": 12.5,
  "total_predictions": 1234
}
```

## Backend API

### Base URL
```
http://localhost:8000/api/v1
```

### REST Endpoints

#### POST /gestures/process

Process gesture data (with AI integration).

**Request:**
```json
{
  "gesture_id": 1,  // Optional: pre-classified gesture
  "confidence": 0.95,  // Optional: pre-calculated confidence
  "landmarks": [0.1, 0.2, 0.3, ...],  // 63 values for AI prediction
  "timestamp": "2024-01-01T12:00:00Z"
}
```

**Response:**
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

#### POST /cursor/command

Execute cursor command.

**Request:**
```json
{
  "action": "move",  // move, click, right_click, scroll, drag
  "x": 100,  // Optional: X coordinate
  "y": 200,  // Optional: Y coordinate
  "scroll_amount": 3,  // Optional: for scroll action
  "button": "left"  // Optional: for click action
}
```

**Response:**
```json
{
  "status": "success",
  "action": "move",
  "x": 100,
  "y": 200
}
```

#### GET /ai/health

Check AI service health through backend.

**Response:**
```json
{
  "status": "healthy",
  "service": "ai-model-service"
}
```

#### GET /ai/stats

Get AI service statistics through backend.

**Response:**
```json
{
  "is_loaded": true,
  "avg_inference_time_ms": 9.2,
  "total_predictions": 1234
}
```

## WebSocket Events

### Gesture WebSocket

**URL:** `ws://localhost:8000/api/v1/gestures/ws`

#### Client → Server

```json
{
  "landmarks": [0.1, 0.2, 0.3, ...],  // 63 values
  "user_id": "user123",  // Optional
  "session_id": "session456",  // Optional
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

**Error Response:**
```json
{
  "error": "Invalid landmarks",
  "gesture_id": 0,
  "confidence": 0.0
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

**Error Response:**
```json
{
  "status": "error",
  "message": "Invalid action"
}
```

## Event Types

### Event Bus Events

```python
EventType.GESTURE_DETECTED
EventType.CURSOR_MOVE
EventType.CURSOR_CLICK
EventType.GESTURE_PROCESSED
EventType.AI_PREDICTION
EventType.ERROR
EventType.STATUS_UPDATE
```

## Error Codes

### HTTP Status Codes

- `200` - Success
- `400` - Bad Request (invalid input)
- `401` - Unauthorized (missing/invalid token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error
- `503` - Service Unavailable (circuit breaker open)

### WebSocket Close Codes

- `1000` - Normal closure
- `1001` - Going away
- `1006` - Abnormal closure
- `1011` - Internal error

## Rate Limiting

- **AI Service**: No rate limiting (local service)
- **Backend API**: No rate limiting (can be added)
- **WebSocket**: Connection-based (one per user)

## Authentication

### REST API

Include JWT token in Authorization header:
```
Authorization: Bearer <token>
```

### WebSocket

Token can be passed as:
1. Query parameter: `ws://localhost:8000/api/v1/gestures/ws?token=<token>`
2. First message: `{"token": "<token>", ...}`

## Data Formats

### Landmarks Format

Array of 63 float values representing 21 hand landmarks:
- Each landmark: [x, y, z]
- Total: 21 × 3 = 63 values
- Normalized coordinates (0.0 - 1.0)

### Gesture IDs

- `0` - idle
- `1` - point
- `2` - click
- `3` - right_click
- `4` - scroll_up
- `5` - scroll_down
- `6` - drag

### Actions

- `move` - Move cursor
- `click` - Left click
- `right_click` - Right click
- `scroll` - Scroll (with scroll_amount)
- `drag` - Drag and drop

## Timestamps

All timestamps use ISO 8601 format:
```
2024-01-01T12:00:00.000Z
```

## Versioning

Current API version: `v1`

Version included in URL: `/api/v1/...`

