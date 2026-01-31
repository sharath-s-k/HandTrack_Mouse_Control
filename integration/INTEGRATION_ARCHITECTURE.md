# Integration Architecture

## System Overview

The Virtual Mouse system integrates three main components:
1. **AI Service** - Gesture recognition model inference
2. **Backend API** - REST API and WebSocket server
3. **Frontend** - React dashboard with real-time UI

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   React UI   │  │  WebSocket   │  │   REST API   │          │
│  │  Components  │  │   Client     │  │   Client     │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
└─────────┼─────────────────┼─────────────────┼──────────────────┘
          │                 │                 │
          │ WebSocket       │ WebSocket       │ HTTP
          │ (Real-time)     │ (Real-time)     │ (REST)
          │                 │                 │
┌─────────┼─────────────────┼─────────────────┼──────────────────┐
│         │                 │                 │                   │
│  ┌──────▼─────────────────▼─────────────────▼──────┐          │
│  │           BACKEND API SERVER                      │          │
│  │  ┌──────────────────────────────────────────┐   │          │
│  │  │  WebSocket Handlers                      │   │          │
│  │  │  - Gesture WebSocket                     │   │          │
│  │  │  - Cursor WebSocket                      │   │          │
│  │  └──────────────┬──────────────────────────┘   │          │
│  │  ┌──────────────▼──────────────────────────┐     │          │
│  │  │  Gesture Service                        │     │          │
│  │  │  - Processing                            │     │          │
│  │  │  - Smoothing                            │     │          │
│  │  │  - Action Mapping                       │     │          │
│  │  └──────────────┬──────────────────────────┘     │          │
│  │  ┌──────────────▼──────────────────────────┐     │          │
│  │  │  AI Service Client                       │     │          │
│  │  │  - HTTP Client                           │     │          │
│  │  │  - Retry Logic                           │     │          │
│  │  │  - Circuit Breaker                       │     │          │
│  │  └──────────────┬──────────────────────────┘     │          │
│  └─────────────────┼────────────────────────────────┘          │
│                    │ HTTP                                        │
│                    │                                             │
┌────────────────────▼───────────────────────────────────────────┐
│                    AI SERVICE                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  FastAPI Server                                          │  │
│  │  - /predict endpoint                                      │  │
│  │  - /health endpoint                                       │  │
│  │  - /stats endpoint                                        │  │
│  └──────────────┬───────────────────────────────────────────┘  │
│  ┌──────────────▼───────────────────────────────────────────┐  │
│  │  Model Service                                            │  │
│  │  - TensorFlow Model                                       │  │
│  │  - Preprocessor                                           │  │
│  │  - Inference Engine                                       │  │
│  └───────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Real-time Gesture Processing Flow

```
1. Frontend captures camera frame
   ↓
2. MediaPipe extracts hand landmarks (63 values)
   ↓
3. Frontend sends landmarks via WebSocket to Backend
   ↓
4. Backend receives landmarks
   ↓
5. Backend sends landmarks to AI Service via HTTP
   ↓
6. AI Service preprocesses landmarks
   ↓
7. AI Service runs model inference
   ↓
8. AI Service returns prediction (gesture_id, confidence)
   ↓
9. Backend applies smoothing and validation
   ↓
10. Backend maps gesture to action
   ↓
11. Backend sends result to Frontend via WebSocket
   ↓
12. Frontend updates UI (visualization, cursor preview)
   ↓
13. If action exists, Frontend sends cursor command
   ↓
14. Backend executes cursor command via PyAutoGUI
```

### Cursor Control Flow

```
1. Frontend receives gesture action
   ↓
2. Frontend sends cursor command via WebSocket
   ↓
3. Backend receives command
   ↓
4. Backend validates command
   ↓
5. Backend executes via Cursor Service (PyAutoGUI)
   ↓
6. Backend sends confirmation to Frontend
   ↓
7. Frontend updates cursor preview
```

## Component Communication

### WebSocket Events

#### Gesture WebSocket (`/api/v1/gestures/ws`)

**Client → Server:**
```json
{
  "landmarks": [0.1, 0.2, 0.3, ...],  // 63 values
  "user_id": "user123",
  "session_id": "session456",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

**Server → Client:**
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

#### Cursor WebSocket (`/api/v1/cursor/ws`)

**Client → Server:**
```json
{
  "action": "move",
  "x": 100,
  "y": 200
}
```

**Server → Client:**
```json
{
  "status": "success",
  "action": "move",
  "x": 100,
  "y": 200
}
```

### REST API Endpoints

#### AI Service Integration

- `GET /api/v1/ai/health` - Check AI service health
- `GET /api/v1/ai/stats` - Get AI service statistics

#### Gesture Processing

- `POST /api/v1/gestures/process` - Process gesture (with AI)
- `GET /api/v1/gestures/logs` - Get gesture logs

#### Cursor Control

- `POST /api/v1/cursor/command` - Execute cursor command

## Error Recovery

### Retry Strategy

- **Max Retries**: 3
- **Initial Delay**: 100ms
- **Max Delay**: 2s
- **Exponential Backoff**: 2x
- **Jitter**: Enabled

### Circuit Breaker

- **Failure Threshold**: 5 failures
- **Recovery Timeout**: 30s
- **Half-Open Max Calls**: 3

### Error Handling Flow

```
1. Request fails
   ↓
2. Check circuit breaker state
   ↓
3. If closed/half-open: Retry with backoff
   ↓
4. If retries exhausted: Record failure
   ↓
5. If threshold reached: Open circuit breaker
   ↓
6. After timeout: Attempt recovery (half-open)
   ↓
7. If successful: Close circuit breaker
```

## Latency Optimization

### Strategies

1. **Async Processing**
   - Non-blocking I/O operations
   - Concurrent request handling
   - Parallel AI inference

2. **Connection Pooling**
   - Reuse HTTP connections
   - WebSocket persistent connections
   - Database connection pooling

3. **Caching**
   - Model warmup
   - Preprocessor state caching
   - Configuration caching

4. **Batch Processing**
   - Frame buffering
   - Batch predictions (future)
   - Command queuing

5. **Optimization Targets**
   - Total latency: < 50ms
   - AI inference: < 10ms
   - Network: < 5ms
   - Processing: < 5ms

## Performance Metrics

### Latency Breakdown

```
Total: ~30-50ms
├── Network (Frontend → Backend): ~2-5ms
├── Backend Processing: ~3-5ms
├── AI Service Call: ~5-10ms
│   ├── Network (Backend → AI): ~1-2ms
│   ├── Preprocessing: ~1-2ms
│   └── Model Inference: ~3-6ms
├── Smoothing: ~1-2ms
└── Network (Backend → Frontend): ~2-5ms
```

### Throughput

- **Gestures/second**: 30-60 fps
- **Concurrent connections**: 100+
- **AI predictions/second**: 100+

## Deployment

### Service Ports

- **Frontend**: 3000
- **Backend API**: 8000
- **AI Service**: 8001

### Startup Order

1. Start AI Service
2. Start Backend API
3. Start Frontend

### Health Checks

- AI Service: `http://localhost:8001/health`
- Backend API: `http://localhost:8000/health`
- Frontend: `http://localhost:3000`

## Monitoring

### Metrics to Track

- Request latency
- Error rates
- Circuit breaker state
- AI inference time
- WebSocket connections
- FPS (frames per second)

### Logging

- Structured logging
- Request/response logging
- Error logging with stack traces
- Performance metrics logging

