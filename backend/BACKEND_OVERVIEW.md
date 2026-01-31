# Backend System Overview

## Architecture

The backend system is built with FastAPI and provides a complete REST API and WebSocket server for the Virtual Mouse application.

## Components

### 1. API Layer (`app/api/v1/`)

#### Authentication (`auth.py`)
- User registration and login
- JWT token generation
- User profile management

#### Gestures (`gestures.py`)
- Process gesture data
- Get gesture logs
- WebSocket for real-time gesture processing

#### Cursor Control (`cursor.py`)
- Execute cursor commands
- WebSocket for real-time cursor control

#### Sessions (`sessions.py`)
- Create and manage user sessions
- Session tracking and cleanup

#### Configuration (`config.py`)
- Get system configuration
- Public configuration endpoint

### 2. Core Services (`app/core/`)

#### Database (`database.py`)
- MongoDB connection management
- Index creation
- Connection pooling

#### Authentication (`auth.py`)
- JWT token validation
- User authentication dependencies
- Optional authentication

#### Security (`security.py`)
- Password hashing (bcrypt)
- JWT token creation and validation
- Cryptographic utilities

#### Logging (`logging_config.py`)
- Centralized logging configuration
- File and console handlers
- Log rotation

#### Exceptions (`exceptions.py`)
- Custom exception classes
- Error handling

### 3. Services (`app/services/`)

#### Cursor Service (`cursor_service.py`)
- OS-level mouse control using PyAutoGUI
- Cursor smoothing
- Command execution

#### Gesture Service (`gesture_service.py`)
- Gesture processing
- Prediction smoothing
- Gesture-to-action mapping
- Logging

#### Session Service (`session_service.py`)
- Session creation and management
- Session expiration
- Activity tracking

### 4. Models (`app/models/`)

#### User Model (`user.py`)
- User data structure
- Registration and update schemas

#### Session Model (`session.py`)
- Session data structure
- Session metadata

#### Gesture Model (`gesture.py`)
- Gesture data structures
- Cursor command models
- Log models

## API Endpoints Summary

### REST Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/auth/register` | Register user | No |
| POST | `/api/v1/auth/login` | Login | No |
| GET | `/api/v1/auth/me` | Get current user | Yes |
| POST | `/api/v1/auth/logout` | Logout | Yes |
| GET | `/api/v1/users/me` | Get profile | Yes |
| PUT | `/api/v1/users/me` | Update profile | Yes |
| POST | `/api/v1/gestures/process` | Process gesture | Optional |
| GET | `/api/v1/gestures/logs` | Get logs | Yes |
| POST | `/api/v1/cursor/command` | Execute command | Optional |
| POST | `/api/v1/sessions/create` | Create session | Yes |
| GET | `/api/v1/sessions/` | Get sessions | Yes |
| GET | `/api/v1/config/` | Get config | Yes |
| GET | `/api/v1/config/public` | Public config | No |

### WebSocket Endpoints

| Endpoint | Description |
|----------|-------------|
| `/api/v1/gestures/ws` | Real-time gesture processing |
| `/api/v1/cursor/ws` | Real-time cursor control |

## Data Flow

### Gesture Processing Flow

```
Client → POST /api/v1/gestures/process
  ↓
GestureService.process_gesture()
  ↓
Smoothing & Validation
  ↓
Map to Action
  ↓
Log to Database (if authenticated)
  ↓
Return Action
```

### Cursor Control Flow

```
Client → POST /api/v1/cursor/command
  ↓
CursorService.execute_command()
  ↓
Smooth Coordinates
  ↓
PyAutoGUI Execution
  ↓
Return Status
```

### WebSocket Flow

```
Client → WebSocket Connection
  ↓
Receive Gesture/Command Data
  ↓
Process (same as REST)
  ↓
Send Response
  ↓
Loop
```

## Security Features

1. **JWT Authentication**
   - Token-based authentication
   - Configurable expiration
   - Secure token generation

2. **Password Security**
   - Bcrypt hashing
   - No plaintext storage

3. **CORS Protection**
   - Configurable allowed origins
   - Credential support

4. **Input Validation**
   - Pydantic models
   - Type checking
   - Range validation

5. **Error Handling**
   - Custom exceptions
   - Proper HTTP status codes
   - Error logging

6. **Security Headers**
   - X-Content-Type-Options
   - X-Frame-Options
   - X-XSS-Protection
   - HSTS

## Database Schema

### Collections

1. **users**
   - User accounts
   - Authentication data
   - Profile information

2. **sessions**
   - User sessions
   - Expiration tracking
   - Activity logs

3. **gesture_logs**
   - Gesture history
   - User tracking
   - Analytics data

## Configuration

All configuration is managed through:
- `config.py` - Python configuration
- `.env` file - Environment variables
- Environment variables - Runtime override

## Logging

Logs are written to:
- Console (stdout/stderr)
- File: `logs/app.log`
- Rotating file handler (10MB, 5 backups)

Log levels:
- DEBUG: Detailed debugging
- INFO: General information
- WARNING: Warnings
- ERROR: Errors
- CRITICAL: Critical issues

## Error Handling

Custom exception hierarchy:
- `AppException` - Base exception
- `AuthenticationError` - Auth failures
- `AuthorizationError` - Permission denied
- `NotFoundError` - Resource not found
- `ValidationError` - Invalid input
- `DatabaseError` - DB issues

## Performance

- Async/await for I/O operations
- Connection pooling for MongoDB
- Efficient WebSocket handling
- Minimal latency for real-time operations

## Deployment

### Development
```bash
python run.py
# or
uvicorn app.main:app --reload
```

### Production
- Use Gunicorn with Uvicorn workers
- Configure proper CORS
- Use environment variables
- Enable HTTPS
- Setup MongoDB authentication

### Docker
```bash
docker-compose up
```

## Testing

Example client code in `examples/client_example.py`:
- REST API usage
- WebSocket connections
- Authentication flow
- Error handling

## Monitoring

- Request logging
- Error tracking
- Performance metrics (X-Process-Time header)
- Database query logging

## Future Enhancements

- Rate limiting
- API versioning
- GraphQL support
- Real-time analytics
- Webhook support
- Multi-device support

