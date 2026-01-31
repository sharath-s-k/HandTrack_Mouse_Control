# Virtual Mouse Backend API

Complete backend system for Virtual Mouse Hand Gesture Recognition with REST API, WebSocket support, authentication, and MongoDB integration.

## Features

- ✅ REST API using FastAPI
- ✅ WebSocket support for real-time control
- ✅ JWT-based authentication
- ✅ MongoDB database integration
- ✅ Session management
- ✅ Gesture processing API
- ✅ Cursor control service (PyAutoGUI)
- ✅ Comprehensive logging
- ✅ Error handling and security
- ✅ Configuration management

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py          # Authentication endpoints
│   │       ├── users.py         # User management
│   │       ├── gestures.py      # Gesture processing
│   │       ├── cursor.py        # Cursor control
│   │       ├── sessions.py      # Session management
│   │       └── config.py        # Configuration API
│   ├── core/
│   │   ├── database.py          # MongoDB connection
│   │   ├── auth.py              # Auth dependencies
│   │   ├── security.py          # Security utilities
│   │   ├── exceptions.py        # Custom exceptions
│   │   └── logging_config.py   # Logging setup
│   ├── models/
│   │   ├── user.py              # User model
│   │   ├── session.py           # Session model
│   │   └── gesture.py           # Gesture models
│   ├── services/
│   │   ├── cursor_service.py    # Mouse control service
│   │   ├── gesture_service.py  # Gesture processing
│   │   └── session_service.py  # Session management
│   └── main.py                  # FastAPI application
├── config.py                    # Configuration
├── requirements.txt             # Dependencies
├── run.py                       # Server startup
└── .env.example                 # Environment variables template
```

## Installation

1. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Setup MongoDB:
   - Install MongoDB locally or use MongoDB Atlas
   - Update `MONGODB_URL` in `.env` file

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

4. Run the server:
```bash
python run.py
```

Or using uvicorn directly:
```bash
uvicorn app.main:app --reload
```

## API Endpoints

### Authentication (`/api/v1/auth`)

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get token
- `GET /api/v1/auth/me` - Get current user info
- `POST /api/v1/auth/logout` - Logout

### Users (`/api/v1/users`)

- `GET /api/v1/users/me` - Get my profile
- `PUT /api/v1/users/me` - Update my profile
- `GET /api/v1/users/{user_id}` - Get user by ID (admin)

### Gestures (`/api/v1/gestures`)

- `POST /api/v1/gestures/process` - Process gesture data
- `GET /api/v1/gestures/logs` - Get gesture logs
- `WS /api/v1/gestures/ws` - WebSocket for real-time gestures

### Cursor Control (`/api/v1/cursor`)

- `POST /api/v1/cursor/command` - Execute cursor command
- `WS /api/v1/cursor/ws` - WebSocket for real-time cursor control

### Sessions (`/api/v1/sessions`)

- `POST /api/v1/sessions/create` - Create session
- `GET /api/v1/sessions/` - Get my sessions
- `GET /api/v1/sessions/{session_id}` - Get session
- `DELETE /api/v1/sessions/{session_id}` - Delete session

### Configuration (`/api/v1/config`)

- `GET /api/v1/config/` - Get system config (auth required)
- `GET /api/v1/config/public` - Get public config

## WebSocket Usage

### Gesture WebSocket

```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/gestures/ws');

ws.onopen = () => {
  ws.send(JSON.stringify({
    gesture_id: 1,
    confidence: 0.95,
    landmarks: [...]
  }));
};

ws.onmessage = (event) => {
  const result = JSON.parse(event.data);
  console.log(result);
};
```

### Cursor WebSocket

```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/cursor/ws');

ws.onopen = () => {
  ws.send(JSON.stringify({
    action: "move",
    x: 100,
    y: 200
  }));
};
```

## Authentication

The API uses JWT tokens for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <token>
```

## Database Schema

### Users Collection
- `_id`: User ID
- `username`: Unique username
- `email`: Unique email
- `password`: Hashed password
- `full_name`: Full name
- `is_active`: Active status
- `is_admin`: Admin status
- `created_at`: Creation timestamp
- `updated_at`: Update timestamp

### Sessions Collection
- `_id`: Session ID
- `user_id`: User ID
- `session_id`: Unique session identifier
- `expires_at`: Expiration timestamp
- `metadata`: Additional metadata
- `created_at`: Creation timestamp
- `last_activity`: Last activity timestamp

### Gesture Logs Collection
- `_id`: Log ID
- `user_id`: User ID
- `session_id`: Session ID
- `gesture_id`: Gesture ID
- `gesture_name`: Gesture name
- `confidence`: Confidence score
- `landmarks`: Hand landmarks
- `timestamp`: Timestamp

## Configuration

Edit `config.py` or set environment variables:

- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)
- `MONGODB_URL`: MongoDB connection string
- `SECRET_KEY`: JWT secret key
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration
- `MOUSE_SMOOTHING`: Cursor smoothing factor
- `SCROLL_SENSITIVITY`: Scroll sensitivity
- `GESTURE_CONFIDENCE_THRESHOLD`: Minimum confidence

## Security Features

- JWT token authentication
- Password hashing with bcrypt
- CORS middleware
- Input validation with Pydantic
- Error handling and logging
- Session management
- Role-based access control

## Logging

Logs are written to:
- Console (stdout)
- File: `logs/app.log` (with rotation)

Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

## Error Handling

Custom exceptions:
- `AuthenticationError`: 401 Unauthorized
- `AuthorizationError`: 403 Forbidden
- `NotFoundError`: 404 Not Found
- `ValidationError`: 422 Unprocessable Entity
- `DatabaseError`: 500 Internal Server Error

## API Documentation

Interactive API documentation available at:
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

## Testing

Example API calls:

```bash
# Register user
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"password123"}'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login?username=testuser&password=password123"

# Process gesture
curl -X POST "http://localhost:8000/api/v1/gestures/process" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"gesture_id":1,"confidence":0.95}'
```

## Development

Run in development mode with auto-reload:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Production

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Use a production ASGI server (Gunicorn with Uvicorn workers)
3. Configure proper CORS origins
4. Use environment variables for secrets
5. Enable HTTPS
6. Setup proper MongoDB authentication

