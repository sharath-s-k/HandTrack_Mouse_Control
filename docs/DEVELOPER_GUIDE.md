# Developer Guide

Complete developer documentation for Virtual Mouse Hand Gesture Recognition system.

## Table of Contents

- [Architecture](#architecture)
- [Development Setup](#development-setup)
- [Code Structure](#code-structure)
- [API Development](#api-development)
- [Frontend Development](#frontend-development)
- [AI Model Development](#ai-model-development)
- [Testing](#testing)
- [Contributing](#contributing)

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND                              │
│  React + Vite + Tailwind CSS                                │
│  - Real-time UI updates                                     │
│  - WebSocket client                                         │
│  - State management (Zustand)                              │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP/WebSocket
┌────────────────────▼────────────────────────────────────────┐
│                      BACKEND API                            │
│  FastAPI + MongoDB + Motor                                  │
│  - REST endpoints                                           │
│  - WebSocket handlers                                       │
│  - Authentication (JWT)                                     │
│  - Business logic                                           │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP
┌────────────────────▼────────────────────────────────────────┐
│                      AI SERVICE                             │
│  FastAPI + TensorFlow                                       │
│  - Model inference                                          │
│  - Preprocessing                                            │
│  - Prediction API                                           │
└─────────────────────────────────────────────────────────────┘
```

### Component Architecture

#### Backend Services

- **Gesture Service**: Processes gestures, applies smoothing
- **Cursor Service**: Executes mouse commands via PyAutoGUI
- **Session Service**: Manages user sessions
- **AI Service Client**: Communicates with AI service

#### Frontend Components

- **Camera View**: Live camera feed component
- **Gesture Visualization**: Displays recognized gestures
- **Cursor Preview**: Shows cursor position
- **Control Panel**: Gesture control management
- **Status Panel**: System health monitoring

### Data Flow

See [integration/DATA_FLOW_DIAGRAM.md](../integration/DATA_FLOW_DIAGRAM.md) for detailed data flow.

## Development Setup

### Prerequisites

```bash
# Python 3.11+
python --version

# Node.js 18+
node --version

# MongoDB 7+
mongod --version

# Git
git --version
```

### Initial Setup

```bash
# Clone repository
git clone <repository-url>
cd virtual-mouse

# Setup Python environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install backend dependencies
cd backend
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Install frontend dependencies
cd ../frontend
npm install
```

### Development Mode

```bash
# Terminal 1: AI Service (with hot reload)
cd ai_service
python api_server.py  # Or use uvicorn --reload

# Terminal 2: Backend (with hot reload)
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 3: Frontend (with hot reload)
cd frontend
npm run dev
```

### IDE Setup

#### VS Code

Recommended extensions:
- Python
- Pylance
- ESLint
- Prettier
- Tailwind CSS IntelliSense

Settings (`.vscode/settings.json`):
```json
{
  "python.linting.enabled": true,
  "python.formatting.provider": "black",
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  }
}
```

## Code Structure

### Backend Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/          # API version 1 endpoints
│   ├── core/        # Core utilities
│   │   ├── auth.py  # Authentication
│   │   ├── database.py
│   │   └── security.py
│   ├── models/      # Pydantic models
│   ├── services/    # Business logic
│   └── main.py      # FastAPI app
├── config.py        # Configuration
└── requirements.txt
```

### Frontend Structure

```
frontend/
├── src/
│   ├── components/  # Reusable components
│   ├── pages/       # Page components
│   ├── services/    # API clients
│   ├── stores/     # State management
│   └── App.jsx     # Main app
├── public/
└── package.json
```

### AI Service Structure

```
ai_service/
├── api_server.py    # FastAPI server
├── model_service.py # Model inference
└── requirements.txt
```

## API Development

### Adding New Endpoints

1. **Create endpoint file**:
```python
# backend/app/api/v1/new_feature.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/endpoint")
async def new_endpoint():
    return {"message": "Hello"}
```

2. **Register router**:
```python
# backend/app/api/v1/__init__.py
from app.api.v1 import new_feature

api_router.include_router(new_feature.router, prefix="/new", tags=["New Feature"])
```

3. **Add authentication** (if needed):
```python
from app.core.auth import get_current_user

@router.get("/protected")
async def protected_endpoint(current_user: User = Depends(get_current_user)):
    return {"user": current_user.username}
```

### WebSocket Development

```python
@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Process data
            await websocket.send_json({"result": "processed"})
    except WebSocketDisconnect:
        pass
```

### Error Handling

```python
from app.core.exceptions import AppException, NotFoundError

@router.get("/resource/{id}")
async def get_resource(id: str):
    resource = await get_resource_by_id(id)
    if not resource:
        raise NotFoundError("Resource not found")
    return resource
```

## Frontend Development

### Adding New Components

```jsx
// src/components/NewComponent.jsx
import React from 'react'

export default function NewComponent({ prop1, prop2 }) {
  return (
    <div className="card">
      <h2>{prop1}</h2>
      <p>{prop2}</p>
    </div>
  )
}
```

### Adding New Pages

1. **Create page component**:
```jsx
// src/pages/NewPage.jsx
import Layout from '../components/Layout'

export default function NewPage() {
  return (
    <div>
      <h1>New Page</h1>
    </div>
  )
}
```

2. **Add route**:
```jsx
// src/App.jsx
import NewPage from './pages/NewPage'

<Route path="new-page" element={<NewPage />} />
```

3. **Add navigation**:
```jsx
// src/components/Layout.jsx
{ name: 'New Page', href: '/new-page', icon: Icon }
```

### State Management

```jsx
// Using Zustand
import { useStore } from '../stores/myStore'

function Component() {
  const { data, updateData } = useStore()
  // Use data and updateData
}
```

### API Calls

```jsx
import api from '../services/api'

// GET request
const response = await api.get('/endpoint')
const data = response.data

// POST request
const response = await api.post('/endpoint', { data })
```

## AI Model Development

### Model Architecture

See [MODEL_ARCHITECTURE.md](../MODEL_ARCHITECTURE.md) for model details.

### Training Pipeline

1. **Data Collection**:
```bash
python src/data_collection.py
```

2. **Preprocessing**:
```python
from src.preprocessing import DataPreprocessor

preprocessor = DataPreprocessor()
X, y = preprocessor.load_and_preprocess_data()
```

3. **Training**:
```bash
python src/train.py
```

4. **Evaluation**:
```bash
python src/evaluate.py
```

### Adding New Gestures

1. Update `config.py`:
```python
NUM_GESTURES = 8
GESTURE_NAMES = {
    # ... existing gestures
    7: "new_gesture"
}
```

2. Collect data for new gesture
3. Retrain model
4. Update frontend gesture mapping
5. Update backend action mapping

## Testing

### Backend Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run tests
pytest backend/tests/

# With coverage
pytest backend/tests/ --cov=backend --cov-report=html
```

### Frontend Tests

```bash
# Install test dependencies
npm install --save-dev @testing-library/react @testing-library/jest-dom

# Run tests
npm test

# With coverage
npm test -- --coverage
```

### Integration Tests

```bash
# Test API endpoints
pytest integration/tests/

# Test WebSocket
pytest integration/tests/test_websocket.py
```

## Code Style

### Python

- Follow PEP 8
- Use Black for formatting
- Use type hints
- Docstrings for functions/classes

```python
def process_gesture(
    landmarks: List[float],
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Process gesture from landmarks.
    
    Args:
        landmarks: List of 63 landmark coordinates
        user_id: Optional user ID for logging
    
    Returns:
        Dictionary with gesture prediction
    """
    pass
```

### JavaScript/React

- Follow ESLint rules
- Use Prettier for formatting
- Functional components
- Hooks for state

```jsx
/**
 * Component description
 * @param {Object} props - Component props
 */
export default function Component({ prop1, prop2 }) {
  const [state, setState] = useState(null)
  
  useEffect(() => {
    // Effect logic
  }, [dependencies])
  
  return <div>Content</div>
}
```

## Debugging

### Backend Debugging

```python
# Enable debug mode
DEBUG = True
LOG_LEVEL = "DEBUG"

# Use logging
import logging
logger = logging.getLogger(__name__)
logger.debug("Debug message")
```

### Frontend Debugging

```jsx
// Browser DevTools
console.log("Debug info")
console.error("Error info")

// React DevTools
// Install React DevTools browser extension
```

### WebSocket Debugging

```javascript
// Log WebSocket events
websocket.onopen = () => console.log("Connected")
websocket.onmessage = (event) => console.log("Message:", event.data)
websocket.onerror = (error) => console.error("Error:", error)
```

## Performance Optimization

### Backend

- Use async/await
- Connection pooling
- Caching
- Database indexing

### Frontend

- Code splitting
- Lazy loading
- Memoization
- Virtual scrolling

### AI Service

- Model optimization
- Batch processing
- Caching predictions
- GPU acceleration (if available)

## Contributing

### Development Workflow

1. Fork repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Make changes
4. Write tests
5. Run tests: `pytest` and `npm test`
6. Commit: `git commit -m "Add new feature"`
7. Push: `git push origin feature/new-feature`
8. Create Pull Request

### Code Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests pass
- [ ] Documentation updated
- [ ] No console errors
- [ ] Performance considered
- [ ] Security reviewed

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [TensorFlow Documentation](https://www.tensorflow.org/)
- [MediaPipe Documentation](https://mediapipe.dev/)

---

**Happy Coding! 💻**

