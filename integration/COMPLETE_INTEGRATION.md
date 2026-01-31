# Complete Integration Guide

Full integration of AI model, backend, and frontend for Virtual Mouse system.

## System Components

1. **AI Service** (Port 8001) - Model inference service
2. **Backend API** (Port 8000) - REST API and WebSocket server
3. **Frontend** (Port 3000) - React dashboard

## Quick Start

### 1. Prerequisites

- Python 3.8+
- Node.js 18+
- MongoDB (running)
- Trained model files:
  - `models/gesture_model.h5`
  - `models/preprocessor.pkl`

### 2. Start Services

```bash
# Option 1: Use startup script
chmod +x integration/start_services.sh
./integration/start_services.sh

# Option 2: Start individually
# Terminal 1
cd ai_service && python api_server.py

# Terminal 2
cd backend && python run.py

# Terminal 3
cd frontend && npm run dev
```

### 3. Verify Integration

```bash
# Check AI Service
curl http://localhost:8001/health

# Check Backend
curl http://localhost:8000/health

# Check Backend → AI connection
curl http://localhost:8000/api/v1/ai/health
```

## Integration Points

### 1. AI Service → Backend

**Connection:** HTTP client in `backend/app/services/ai_service_client.py`

**Flow:**
```
Backend receives landmarks
  ↓
AI Service Client sends HTTP POST to AI Service
  ↓
AI Service returns prediction
  ↓
Backend processes result
```

**Configuration:**
- AI Service URL: `http://localhost:8001`
- Timeout: 1.0s
- Retries: 3
- Circuit breaker: Enabled

### 2. Backend → Frontend

**Connection:** WebSocket connections

**Flows:**
- Gesture WebSocket: Real-time gesture processing
- Cursor WebSocket: Real-time cursor control

**Configuration:**
- WebSocket URL: `ws://localhost:8000/api/v1/gestures/ws`
- Cursor URL: `ws://localhost:8000/api/v1/cursor/ws`
- Auto-reconnect: Enabled
- Max reconnects: 5

### 3. Frontend → Backend

**Connection:** REST API + WebSocket

**Endpoints:**
- Authentication: `/api/v1/auth/*`
- Gestures: `/api/v1/gestures/*`
- Cursor: `/api/v1/cursor/*`
- Config: `/api/v1/config/*`

## Data Flow Example

### Complete Request-Response Cycle

1. **User shows hand to camera**
   - Frontend captures frame
   - MediaPipe extracts landmarks (63 values)

2. **Frontend sends to Backend**
   ```json
   {
     "landmarks": [0.1, 0.2, 0.3, ...],
     "user_id": "user123"
   }
   ```

3. **Backend processes**
   - Validates landmarks
   - Calls AI Service

4. **AI Service predicts**
   ```json
   {
     "gesture_id": 1,
     "confidence": 0.95
   }
   ```

5. **Backend maps to action**
   ```json
   {
     "gesture_id": 1,
     "gesture_name": "point",
     "action": {"action": "move"}
   }
   ```

6. **Frontend receives and updates UI**
   - Updates gesture visualization
   - Updates cursor preview

7. **Frontend sends cursor command**
   ```json
   {
     "action": "move",
     "x": 100,
     "y": 200
   }
   ```

8. **Backend executes**
   - PyAutoGUI moves cursor
   - Returns success

## Error Handling

### Retry Strategy

- **Max retries:** 3
- **Initial delay:** 100ms
- **Exponential backoff:** 2x
- **Max delay:** 2s

### Circuit Breaker

- **Failure threshold:** 5
- **Recovery timeout:** 30s
- **Half-open max calls:** 3

### Error Recovery Flow

```
Error → Retry (3 attempts)
  ↓
Still failing → Circuit breaker opens
  ↓
Wait 30s → Half-open state
  ↓
Test (3 calls) → Success → Closed
  ↓
Failure → Open again
```

## Performance Optimization

### Latency Targets

- **Total:** < 50ms
- **AI inference:** < 10ms
- **Network:** < 5ms each hop
- **Processing:** < 5ms

### Optimization Techniques

1. **Async Processing**
   - Non-blocking I/O
   - Concurrent requests
   - Parallel processing

2. **Connection Reuse**
   - HTTP connection pooling
   - WebSocket persistent connections
   - Database connection pooling

3. **Caching**
   - Model warmup
   - Preprocessor state
   - Configuration cache

4. **Frame Buffering**
   - Skip frames if processing slow
   - Process latest frame only
   - Queue management

## Monitoring

### Health Checks

```bash
# AI Service
curl http://localhost:8001/health

# Backend
curl http://localhost:8000/health

# Backend → AI
curl http://localhost:8000/api/v1/ai/health
```

### Statistics

```bash
# AI Service stats
curl http://localhost:8001/stats

# Backend AI stats
curl http://localhost:8000/api/v1/ai/stats
```

### Metrics to Monitor

- Request latency
- Error rates
- Circuit breaker state
- AI inference time
- WebSocket connections
- FPS

## Troubleshooting

### AI Service Not Responding

1. Check if service is running: `curl http://localhost:8001/health`
2. Verify model files exist
3. Check logs for errors
4. Verify port 8001 is available

### Backend Can't Connect to AI

1. Check AI service health
2. Check network connectivity
3. Verify CORS settings
4. Check backend logs

### WebSocket Connection Fails

1. Verify backend is running
2. Check WebSocket URL in frontend
3. Verify authentication
4. Check browser console

### High Latency

1. Check AI inference time
2. Monitor network latency
3. Check frame processing rate
4. Verify no blocking operations

## Testing Integration

### Manual Test

1. Start all services
2. Open frontend: http://localhost:3000
3. Login
4. Navigate to Camera View
5. Enable camera
6. Perform gestures
7. Verify:
   - Gesture recognition works
   - Cursor moves
   - UI updates in real-time

### Automated Test

```bash
# Test AI Service
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"landmarks": [0.1]*63}'

# Test Backend → AI
curl http://localhost:8000/api/v1/ai/health

# Test WebSocket (use WebSocket client)
# Connect to ws://localhost:8000/api/v1/gestures/ws
# Send: {"landmarks": [0.1]*63}
```

## Production Deployment

### Requirements

1. Process manager (PM2, systemd)
2. Reverse proxy (Nginx)
3. HTTPS enabled
4. Environment variables for secrets
5. Log rotation
6. Monitoring and alerts

### Configuration

- Set `DEBUG=False` in all services
- Use environment variables
- Configure proper CORS
- Enable HTTPS
- Setup monitoring

## Architecture Files

- `INTEGRATION_ARCHITECTURE.md` - System architecture
- `API_CONTRACTS.md` - API documentation
- `DATA_FLOW_DIAGRAM.md` - Data flow visualization
- `README.md` - Quick reference

## Support

For issues:
1. Check logs
2. Verify all services running
3. Check health endpoints
4. Review error messages
5. Check network connectivity

