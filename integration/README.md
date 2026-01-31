# Integration Guide

Complete integration of AI model, backend, and frontend for Virtual Mouse system.

## Quick Start

### 1. Start All Services

```bash
chmod +x start_services.sh
./start_services.sh
```

Or start individually:

```bash
# Terminal 1: AI Service
cd ai_service
python api_server.py

# Terminal 2: Backend API
cd backend
python run.py

# Terminal 3: Frontend
cd frontend
npm run dev
```

### 2. Verify Services

- AI Service: http://localhost:8001/health
- Backend API: http://localhost:8000/health
- Frontend: http://localhost:3000

## Architecture

See `INTEGRATION_ARCHITECTURE.md` for detailed architecture documentation.

## Data Flow

1. **Frontend** captures camera → extracts landmarks
2. **Frontend** sends landmarks via WebSocket to **Backend**
3. **Backend** forwards to **AI Service** for prediction
4. **AI Service** returns gesture prediction
5. **Backend** processes and maps to action
6. **Backend** sends result to **Frontend** via WebSocket
7. **Frontend** updates UI and sends cursor commands
8. **Backend** executes cursor commands

## API Contracts

### AI Service API

**POST /predict**
```json
Request:
{
  "landmarks": [0.1, 0.2, 0.3, ...],  // 63 values
  "timestamp": 1234567890.123
}

Response:
{
  "gesture_id": 1,
  "confidence": 0.95,
  "probabilities": [0.01, 0.95, 0.02, ...],
  "inference_time_ms": 8.5,
  "avg_inference_time_ms": 9.2
}
```

### Backend API

**WebSocket: /api/v1/gestures/ws**

See `INTEGRATION_ARCHITECTURE.md` for WebSocket event formats.

## Error Recovery

- Automatic retry with exponential backoff
- Circuit breaker pattern for service protection
- Graceful degradation on failures
- Error logging and monitoring

## Performance

- Target latency: < 50ms end-to-end
- AI inference: < 10ms
- Throughput: 30-60 fps
- Concurrent connections: 100+

## Troubleshooting

### AI Service not responding

1. Check if model file exists: `models/gesture_model.h5`
2. Check if preprocessor exists: `models/preprocessor.pkl`
3. Verify port 8001 is available
4. Check logs for errors

### Backend can't connect to AI Service

1. Verify AI Service is running: `curl http://localhost:8001/health`
2. Check network connectivity
3. Verify CORS settings
4. Check backend logs

### WebSocket connection fails

1. Verify backend is running
2. Check WebSocket URL in frontend
3. Verify authentication token
4. Check browser console for errors

## Monitoring

### Health Checks

```bash
# AI Service
curl http://localhost:8001/health

# Backend API
curl http://localhost:8000/health

# AI Service Stats
curl http://localhost:8001/stats

# Backend AI Service Status
curl http://localhost:8000/api/v1/ai/health
```

### Logs

- AI Service: Console output
- Backend: `backend/logs/app.log`
- Frontend: Browser console

## Development

### Testing Integration

1. Start all services
2. Open frontend in browser
3. Login to system
4. Navigate to Camera View
5. Enable camera and test gestures

### Debugging

Enable debug logging:

```python
# In backend/config.py
LOG_LEVEL = "DEBUG"
```

## Production Deployment

1. Use process manager (PM2, systemd)
2. Configure reverse proxy (Nginx)
3. Enable HTTPS
4. Setup monitoring and alerts
5. Configure log rotation
6. Use environment variables for secrets

