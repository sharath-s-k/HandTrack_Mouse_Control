# Virtual Mouse using Hand Gesture Recognition

A complete AI-powered system for controlling your computer mouse using hand gestures captured via webcam. This project integrates machine learning, real-time processing, and modern web technologies to provide an intuitive gesture-based mouse control experience.

![Virtual Mouse](https://img.shields.io/badge/AI-Powered-blue) ![Python](https://img.shields.io/badge/Python-3.11+-green) ![React](https://img.shields.io/badge/React-18-blue) ![License](https://img.shields.io/badge/License-MIT-yellow)

## 🎯 Features

### Core Features
- **Real-time Hand Gesture Recognition** - 7 gesture classes with 95%+ accuracy
- **Live Camera Feed** - Real-time webcam processing with MediaPipe
- **Cursor Control** - Full mouse control (move, click, scroll, drag)
- **Modern Dashboard** - React-based UI with real-time visualization
- **REST API & WebSocket** - FastAPI backend with real-time communication
- **AI Model Service** - Standalone TensorFlow model inference service
- **User Authentication** - JWT-based secure authentication
- **Session Management** - Track and manage user sessions
- **Calibration System** - Step-by-step gesture calibration
- **Admin Panel** - System administration and monitoring

### Technical Features
- **CNN-based Classification** - Deep learning model for gesture recognition
- **Low Latency** - < 50ms end-to-end processing time
- **High FPS** - 30-60 frames per second
- **Scalable Architecture** - Microservices with Docker support
- **Monitoring** - Prometheus & Grafana integration
- **Error Recovery** - Circuit breaker and retry logic
- **Production Ready** - Complete deployment setup

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Usage](#usage)
- [Architecture](#architecture)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB 7+ (or Docker)
- Webcam

### Quick Installation

```bash
# Clone repository
git clone <repository-url>
cd virtual-mouse

# Setup backend
cd backend
pip install -r requirements.txt
python scripts/init_db.py

# Setup frontend
cd ../frontend
npm install

# Start services
# Terminal 1: AI Service
cd ../ai_service && python api_server.py

# Terminal 2: Backend
cd ../backend && python run.py

# Terminal 3: Frontend
cd ../frontend && npm run dev
```

Access the application at `http://localhost:3000`

## 📦 Installation

See [INSTALLATION.md](docs/INSTALLATION.md) for detailed installation instructions.

## 🏗️ Project Structure

```
virtual-mouse/
├── ai_service/              # AI Model Service
│   ├── api_server.py       # FastAPI server
│   └── model_service.py    # Model inference
├── backend/                 # Backend API
│   ├── app/
│   │   ├── api/            # REST endpoints
│   │   ├── core/           # Core utilities
│   │   ├── models/         # Data models
│   │   └── services/       # Business logic
│   └── config.py           # Configuration
├── frontend/                # React Frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API clients
│   │   └── stores/        # State management
│   └── package.json
├── src/                     # AI Training Code
│   ├── data_collection.py  # Data collection
│   ├── train.py            # Model training
│   ├── evaluate.py         # Model evaluation
│   └── inference.py        # Standalone inference
├── integration/            # Integration layer
│   ├── websocket_pipeline.py
│   ├── event_bus.py
│   └── error_recovery.py
├── deployment/             # Deployment configs
│   ├── scripts/            # Deployment scripts
│   ├── aws/                # AWS configs
│   └── prometheus/         # Monitoring
├── docs/                   # Documentation
│   ├── INSTALLATION.md
│   ├── USER_MANUAL.md
│   ├── DEVELOPER_GUIDE.md
│   └── API_DOCUMENTATION.md
└── docker-compose.yml      # Docker setup
```

## 🎮 Usage

### For Users

See [USER_MANUAL.md](docs/USER_MANUAL.md) for complete user guide.

### Basic Workflow

1. **Start the system** - Launch all services
2. **Login** - Create account or login
3. **Calibrate** - Run calibration wizard
4. **Control** - Use gestures to control mouse:
   - **Point** (index finger) → Move cursor
   - **Click** (index up) → Left click
   - **Right Click** (middle up) → Right click
   - **Scroll Up** (thumb up) → Scroll up
   - **Scroll Down** (thumb down) → Scroll down
   - **Drag** (fist) → Drag and drop

### Gesture Guide

| Gesture | Description | Action |
|---------|-------------|--------|
| 0: Idle | No gesture | No action |
| 1: Point | Index finger extended | Move cursor |
| 2: Click | Index finger up | Left click |
| 3: Right Click | Middle finger up | Right click |
| 4: Scroll Up | Thumb up | Scroll up |
| 5: Scroll Down | Thumb down | Scroll down |
| 6: Drag | Fist | Drag and drop |

## 🏛️ Architecture

### System Architecture

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│  Frontend   │◄────►│   Backend   │◄────►│ AI Service  │
│   (React)   │      │  (FastAPI)  │      │ (TensorFlow)│
└─────────────┘      └─────────────┘      └─────────────┘
      │                     │                     │
      │                     │                     │
      └─────────────────────┴─────────────────────┘
                            │
                     ┌──────▼──────┐
                     │  MongoDB    │
                     └─────────────┘
```

### Data Flow

1. **Frontend** captures camera frame
2. **MediaPipe** extracts hand landmarks
3. **Frontend** sends landmarks via WebSocket
4. **Backend** forwards to **AI Service**
5. **AI Service** predicts gesture
6. **Backend** processes and maps to action
7. **Frontend** updates UI and executes cursor commands

See [DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md) for detailed architecture.

## 📚 Documentation

- **[Installation Guide](docs/INSTALLATION.md)** - Complete setup instructions
- **[User Manual](docs/USER_MANUAL.md)** - End-user documentation
- **[Developer Guide](docs/DEVELOPER_GUIDE.md)** - Development documentation
- **[API Documentation](docs/API_DOCUMENTATION.md)** - Complete API reference
- **[Deployment Guide](deployment/README.md)** - Production deployment

## 🔧 Configuration

### Environment Variables

```bash
# Backend
MONGODB_URL=mongodb://localhost:27017
SECRET_KEY=your-secret-key
AI_SERVICE_URL=http://localhost:8001

# Frontend
VITE_API_URL=http://localhost:8000
```

See [INSTALLATION.md](docs/INSTALLATION.md) for complete configuration.

## 🧪 Training the Model

### Data Collection

```bash
python src/data_collection.py
```

### Training

```bash
python src/train.py
```

### Evaluation

```bash
python src/evaluate.py
```

See [DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md) for training details.

## 🚢 Deployment

### Docker Deployment

```bash
docker-compose up -d
```

### Cloud Deployment

- **AWS**: ECS, EC2, Lambda
- **Vercel**: Frontend hosting
- **Railway**: Full stack deployment

See [deployment/README.md](deployment/README.md) for complete deployment guide.

## 📊 Performance

- **Accuracy**: 95%+ on validation set
- **Latency**: < 50ms end-to-end
- **FPS**: 30-60 frames per second
- **Throughput**: 100+ predictions/second
- **Model Size**: ~200 KB

## 🛠️ Development

### Setup Development Environment

```bash
# Backend
cd backend
pip install -r requirements.txt
python run.py

# Frontend
cd frontend
npm install
npm run dev
```

### Running Tests

```bash
# Backend tests
pytest backend/tests/

# Frontend tests
cd frontend && npm test
```

See [DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md) for development details.

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- MediaPipe for hand detection
- TensorFlow for deep learning
- FastAPI for backend framework
- React for frontend framework

## 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: GitHub Issues
- **Email**: support@virtualmouse.com

## 🗺️ Roadmap

- [ ] Additional gesture classes
- [ ] Multi-hand support
- [ ] Mobile app
- [ ] Voice commands integration
- [ ] Advanced analytics
- [ ] Cloud model serving

---

**Made with ❤️ for gesture-based computing**
