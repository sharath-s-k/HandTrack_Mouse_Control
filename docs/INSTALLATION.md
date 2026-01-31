# Installation Guide

Complete installation guide for Virtual Mouse Hand Gesture Recognition system.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation Methods](#installation-methods)
- [Configuration](#configuration)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **OS**: Windows 10+, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **Webcam**: USB webcam or built-in camera
- **Internet**: Required for initial setup

### Software Requirements

- **Python**: 3.11 or higher
- **Node.js**: 18.x or higher
- **MongoDB**: 7.0 or higher (or Docker)
- **Git**: Latest version
- **Docker** (optional): For containerized deployment

### Verify Prerequisites

```bash
# Check Python
python --version  # Should be 3.11+

# Check Node.js
node --version  # Should be 18.x+

# Check MongoDB
mongod --version  # Should be 7.0+

# Check Docker (optional)
docker --version
```

## Installation Methods

### Method 1: Local Installation (Recommended for Development)

#### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/virtual-mouse.git
cd virtual-mouse
```

#### Step 2: Setup Backend

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python scripts/init_db.py
```

#### Step 3: Setup AI Service

```bash
cd ../ai_service

# Install dependencies
pip install -r requirements.txt

# Ensure model files exist
# Copy trained model to models/ directory
cp ../models/gesture_model.h5 models/
cp ../models/preprocessor.pkl models/
```

#### Step 4: Setup Frontend

```bash
cd ../frontend

# Install dependencies
npm install
```

#### Step 5: Configure Environment

```bash
# Copy example environment file
cp deployment/.env.example .env

# Edit .env with your configuration
nano .env  # or use your preferred editor
```

Required environment variables:
```bash
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=virtual_mouse_db
SECRET_KEY=your-secret-key-here
AI_SERVICE_URL=http://localhost:8001
VITE_API_URL=http://localhost:8000
```

#### Step 6: Start Services

```bash
# Terminal 1: AI Service
cd ai_service
python api_server.py

# Terminal 2: Backend
cd backend
python run.py

# Terminal 3: Frontend
cd frontend
npm run dev
```

### Method 2: Docker Installation (Recommended for Production)

#### Step 1: Install Docker

```bash
# Install Docker Desktop or Docker Engine
# Visit: https://www.docker.com/get-started
```

#### Step 2: Clone and Configure

```bash
git clone https://github.com/yourusername/virtual-mouse.git
cd virtual-mouse

# Copy environment file
cp deployment/.env.example .env

# Edit .env
nano .env
```

#### Step 3: Deploy with Docker Compose

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

#### Step 4: Verify Services

```bash
# Health checks
curl http://localhost:8001/health  # AI Service
curl http://localhost:8000/health  # Backend
curl http://localhost:3000         # Frontend
```

### Method 3: Cloud Deployment

See [deployment/README.md](../deployment/README.md) for cloud deployment instructions.

## Configuration

### Backend Configuration

Edit `backend/config.py` or use environment variables:

```python
# Server
HOST = "0.0.0.0"
PORT = 8000
DEBUG = False

# Database
MONGODB_URL = "mongodb://localhost:27017"
MONGODB_DB_NAME = "virtual_mouse_db"

# Security
SECRET_KEY = "your-secret-key"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# AI Service
AI_SERVICE_URL = "http://localhost:8001"
```

### Frontend Configuration

Edit `frontend/.env`:

```bash
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

### AI Service Configuration

Edit `ai_service/api_server.py` or use environment variables:

```python
MODEL_PATH = "models/gesture_model.h5"
PREPROCESSOR_PATH = "models/preprocessor.pkl"
```

## Model Files Setup

### Option 1: Use Pre-trained Model

1. Download model files:
   ```bash
   # Place in models/ directory
   models/
   ├── gesture_model.h5
   └── preprocessor.pkl
   ```

### Option 2: Train Your Own Model

1. **Collect Data**:
   ```bash
   python src/data_collection.py
   ```

2. **Train Model**:
   ```bash
   python src/train.py
   ```

3. **Evaluate Model**:
   ```bash
   python src/evaluate.py
   ```

Model files will be saved to `models/` directory.

## Database Setup

### MongoDB Installation

#### Option 1: Local MongoDB

```bash
# Ubuntu/Debian
sudo apt-get install mongodb

# macOS
brew install mongodb-community

# Windows
# Download from https://www.mongodb.com/try/download/community
```

#### Option 2: Docker MongoDB

```bash
docker run -d -p 27017:27017 --name mongodb mongo:7
```

#### Option 3: MongoDB Atlas (Cloud)

1. Create account at https://www.mongodb.com/cloud/atlas
2. Create cluster
3. Get connection string
4. Update `MONGODB_URL` in `.env`

### Initialize Database

```bash
cd backend
python scripts/init_db.py
```

This creates:
- Database indexes
- Default admin user (username: `admin`, password: `admin123`)

**⚠️ Change default password in production!**

## Verification

### Check Services

```bash
# AI Service
curl http://localhost:8001/health
# Expected: {"status": "healthy", "service": "ai-model-service"}

# Backend API
curl http://localhost:8000/health
# Expected: {"status": "healthy", "service": "virtual-mouse-api"}

# Frontend
curl http://localhost:3000
# Expected: HTML content
```

### Test API Endpoints

```bash
# Get public config
curl http://localhost:8000/api/v1/config/public

# Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"password123"}'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login?username=testuser&password=password123"
```

### Access Application

1. Open browser: `http://localhost:3000`
2. Register or login
3. Navigate to Camera View
4. Enable camera
5. Test gestures

## Troubleshooting

### Common Issues

#### 1. Port Already in Use

```bash
# Find process using port
# Windows
netstat -ano | findstr :8000

# Linux/macOS
lsof -i :8000

# Kill process or change port in .env
```

#### 2. MongoDB Connection Failed

```bash
# Check if MongoDB is running
# Windows
net start MongoDB

# Linux
sudo systemctl status mongod

# macOS
brew services list

# Check connection string in .env
```

#### 3. Model Files Not Found

```bash
# Verify model files exist
ls -la models/

# Should show:
# gesture_model.h5
# preprocessor.pkl

# If missing, train model or download pre-trained model
```

#### 4. Camera Not Detected

```bash
# Check camera permissions
# Grant camera access in browser/system settings

# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Failed')"
```

#### 5. Dependencies Installation Failed

```bash
# Update pip
pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v

# For specific package issues
pip install --no-cache-dir <package-name>
```

#### 6. Frontend Build Errors

```bash
# Clear cache
rm -rf node_modules package-lock.json
npm cache clean --force

# Reinstall
npm install

# Check Node.js version
node --version  # Should be 18.x+
```

### Debug Mode

Enable debug logging:

```bash
# Backend
export DEBUG=True
export LOG_LEVEL=DEBUG

# Frontend
# Check browser console for errors
```

### Logs

```bash
# Backend logs
tail -f backend/logs/app.log

# Docker logs
docker-compose logs -f backend

# System logs
# Windows: Event Viewer
# Linux: journalctl -u virtual-mouse
```

## Next Steps

After installation:

1. ✅ Read [USER_MANUAL.md](USER_MANUAL.md) for usage
2. ✅ Check [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for API details
3. ✅ Review [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) for development
4. ✅ See [deployment/README.md](../deployment/README.md) for production setup

## Support

If you encounter issues:

1. Check [Troubleshooting](#troubleshooting) section
2. Review logs for error messages
3. Check GitHub Issues
4. Create new issue with:
   - OS and version
   - Error messages
   - Steps to reproduce

---

**Installation complete! 🎉**

