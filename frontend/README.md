# Virtual Mouse Frontend

Modern React dashboard for Virtual Mouse Hand Gesture Recognition system.

## Features

- ✅ Live camera view with gesture recognition
- ✅ Real-time gesture visualization
- ✅ Cursor movement preview
- ✅ Control panel for gesture management
- ✅ Sensitivity and configuration settings
- ✅ Calibration UI
- ✅ User profile management
- ✅ Login/signup authentication
- ✅ Admin panel
- ✅ Real-time status monitoring
- ✅ WebSocket integration for live updates
- ✅ REST API integration

## Tech Stack

- **React 18** - UI framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **React Router** - Routing
- **Zustand** - State management
- **TanStack Query** - Data fetching
- **Axios** - HTTP client
- **WebSockets** - Real-time communication

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components
│   │   ├── Layout.jsx
│   │   ├── CameraView.jsx
│   │   ├── GestureVisualization.jsx
│   │   ├── CursorPreview.jsx
│   │   └── StatusPanel.jsx
│   ├── pages/              # Page components
│   │   ├── Auth/
│   │   │   ├── Login.jsx
│   │   │   └── Signup.jsx
│   │   ├── Dashboard.jsx
│   │   ├── CameraView.jsx
│   │   ├── ControlPanel.jsx
│   │   ├── Settings.jsx
│   │   ├── Profile.jsx
│   │   ├── Calibration.jsx
│   │   └── AdminPanel.jsx
│   ├── services/            # API services
│   │   ├── api.js
│   │   └── websocket.js
│   ├── stores/              # State management
│   │   └── authStore.js
│   ├── App.jsx
│   └── main.jsx
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## Installation

1. Install dependencies:
```bash
npm install
# or
yarn install
```

2. Start development server:
```bash
npm run dev
# or
yarn dev
```

3. Build for production:
```bash
npm run build
# or
yarn build
```

## Configuration

The frontend is configured to connect to the backend API at `http://localhost:8000`. 

Update `vite.config.js` to change the proxy settings if needed.

## Features Overview

### Dashboard
- System overview with statistics
- Real-time gesture visualization
- Cursor preview
- Recent gesture logs
- Status monitoring

### Camera View
- Live camera feed
- Real-time gesture recognition
- FPS monitoring
- Performance metrics

### Control Panel
- Start/stop gesture control
- Test gestures and cursor actions
- Gesture mapping visualization
- Current settings display

### Settings
- Mouse control settings (smoothing, sensitivity)
- Gesture recognition settings (confidence threshold)
- Real-time configuration updates

### Calibration
- Step-by-step calibration wizard
- Hand position calibration
- Gesture recognition calibration
- Sensitivity adjustment

### Profile
- User profile management
- Email and name updates
- Password change

### Admin Panel
- User management (admin only)
- System analytics
- Session monitoring

## API Integration

The frontend integrates with the backend API:

- **Authentication**: `/api/v1/auth/*`
- **Gestures**: `/api/v1/gestures/*`
- **Cursor**: `/api/v1/cursor/*`
- **Sessions**: `/api/v1/sessions/*`
- **Config**: `/api/v1/config/*`
- **Users**: `/api/v1/users/*`

## WebSocket Integration

Real-time communication via WebSockets:

- **Gesture WebSocket**: `ws://localhost:8000/api/v1/gestures/ws`
- **Cursor WebSocket**: `ws://localhost:8000/api/v1/cursor/ws`

## Authentication

- JWT token-based authentication
- Persistent login (localStorage)
- Protected routes
- Automatic token refresh

## Styling

Uses Tailwind CSS with custom configuration:
- Primary color scheme
- Responsive design
- Modern UI components
- Dark mode ready (can be extended)

## Development

### Adding New Pages

1. Create component in `src/pages/`
2. Add route in `src/App.jsx`
3. Add navigation link in `src/components/Layout.jsx`

### Adding New Components

1. Create component in `src/components/`
2. Export and use in pages

### API Calls

Use `api` service` from `src/services/api.js`:

```javascript
import api from '../services/api'

const response = await api.get('/endpoint')
const data = await api.post('/endpoint', payload)
```

### WebSocket Usage

```javascript
import websocketService from '../services/websocket'

websocketService.connectGesture(
  (data) => {
    // Handle gesture data
  },
  (error) => {
    // Handle error
  }
)

websocketService.sendGesture({ gesture_id: 1, confidence: 0.95 })
```

## Production Build

1. Build the application:
```bash
npm run build
```

2. Preview production build:
```bash
npm run preview
```

3. Deploy the `dist/` folder to your hosting service

## Environment Variables

Create `.env` file for environment-specific configuration:

```
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

MIT

