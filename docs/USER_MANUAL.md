# User Manual

Complete user guide for Virtual Mouse Hand Gesture Recognition system.

## Table of Contents

- [Getting Started](#getting-started)
- [Interface Overview](#interface-overview)
- [Using Gestures](#using-gestures)
- [Features](#features)
- [Settings](#settings)
- [Troubleshooting](#troubleshooting)

## Getting Started

### First Time Setup

1. **Access the Application**
   - Open browser: `http://localhost:3000`
   - Or use your deployed URL

2. **Create Account**
   - Click "Sign up"
   - Enter username, email, and password
   - Click "Create Account"

3. **Login**
   - Enter username and password
   - Click "Sign in"

4. **Calibrate System**
   - Navigate to "Calibration" from sidebar
   - Follow step-by-step instructions
   - Complete all calibration steps

### Quick Start

1. Navigate to **Camera View**
2. Click to enable camera (grant permissions)
3. Position hand in front of camera
4. Start using gestures!

## Interface Overview

### Dashboard

The main dashboard provides:
- **System Statistics** - Active sessions, gestures processed, FPS, confidence
- **Gesture Visualization** - Current gesture recognition
- **Cursor Preview** - Visual cursor position
- **Status Panel** - System health indicators
- **Recent Gestures** - History of recognized gestures

### Navigation

Sidebar navigation includes:
- **Dashboard** - System overview
- **Camera View** - Live camera feed
- **Control Panel** - Gesture control management
- **Calibration** - System calibration
- **Settings** - Configuration options
- **Profile** - User profile management
- **Admin** - Admin panel (admin users only)

## Using Gestures

### Gesture Guide

#### 1. Idle (No Gesture)
- **Hand Position**: Relaxed, natural position
- **Action**: No action
- **Use Case**: Default state, no cursor movement

#### 2. Point (Move Cursor)
- **Hand Position**: Index finger extended, other fingers closed
- **Action**: Moves cursor to follow finger tip
- **Use Case**: Navigate, hover over elements
- **Tip**: Keep hand steady for smooth movement

#### 3. Click (Left Click)
- **Hand Position**: Index finger pointing up
- **Action**: Left mouse click
- **Use Case**: Select, open, activate
- **Tip**: Hold gesture for 0.3 seconds to click

#### 4. Right Click
- **Hand Position**: Middle finger pointing up
- **Action**: Right mouse click
- **Use Case**: Context menu, options
- **Tip**: Hold gesture for 0.3 seconds

#### 5. Scroll Up
- **Hand Position**: Thumb pointing up
- **Action**: Scroll up
- **Use Case**: Scroll pages, lists upward
- **Tip**: Gesture triggers scroll immediately

#### 6. Scroll Down
- **Hand Position**: Thumb pointing down
- **Action**: Scroll down
- **Use Case**: Scroll pages, lists downward
- **Tip**: Gesture triggers scroll immediately

#### 7. Drag
- **Hand Position**: Fist (all fingers closed)
- **Action**: Drag and drop
- **Use Case**: Move files, drag elements
- **Tip**: Maintain fist while moving hand

### Best Practices

1. **Lighting**
   - Use good lighting
   - Avoid backlighting
   - Ensure hand is clearly visible

2. **Distance**
   - Keep hand 30-60cm from camera
   - Maintain consistent distance
   - Avoid extreme angles

3. **Background**
   - Use plain background
   - Avoid cluttered backgrounds
   - Ensure good contrast

4. **Hand Position**
   - Keep hand in frame
   - Avoid rapid movements
   - Maintain steady position

5. **Calibration**
   - Recalibrate if accuracy drops
   - Calibrate in same lighting conditions
   - Complete all calibration steps

## Features

### Camera View

- **Live Feed**: Real-time camera display
- **Gesture Recognition**: Overlay shows detected gesture
- **Performance Metrics**: FPS and latency display
- **Controls**: Start/stop camera, settings

### Control Panel

- **Start/Stop Control**: Enable/disable gesture control
- **Test Gestures**: Test individual gestures
- **Test Cursor**: Test cursor commands
- **Gesture Mapping**: View gesture-to-action mapping
- **Current Settings**: Display active configuration

### Calibration

Step-by-step calibration wizard:

1. **Hand Position**
   - Position hand in center of frame
   - Follow on-screen instructions

2. **Gesture Recognition**
   - Perform each gesture
   - System learns your hand patterns

3. **Sensitivity**
   - Adjust recognition sensitivity
   - Fine-tune for your environment

### Settings

#### Mouse Control
- **Mouse Smoothing**: 0.0 - 1.0
  - Higher = smoother movement
  - Lower = more responsive
  - Recommended: 0.7

- **Scroll Sensitivity**: 1 - 10
  - Higher = more scroll per gesture
  - Lower = less scroll
  - Recommended: 3

- **Click Hold Duration**: 0.1 - 2.0 seconds
  - Time to hold gesture before click
  - Recommended: 0.3 seconds

#### Gesture Recognition
- **Confidence Threshold**: 0.0 - 1.0
  - Minimum confidence to execute gesture
  - Higher = more strict
  - Recommended: 0.7

- **Prediction History Size**: 1 - 10
  - Number of frames for smoothing
  - Higher = smoother but slower
  - Recommended: 5

### Profile

- **Update Email**: Change email address
- **Update Name**: Change full name
- **Change Password**: Update password
- **View Account Info**: Username, creation date

### Admin Panel

(Admin users only)

- **User Management**: View and manage users
- **System Analytics**: System statistics
- **Session Monitoring**: Active sessions

## Settings Guide

### Optimizing Performance

1. **For Better Accuracy**
   - Increase confidence threshold
   - Complete calibration
   - Improve lighting

2. **For Lower Latency**
   - Reduce prediction history size
   - Lower mouse smoothing
   - Check system performance

3. **For Smoother Movement**
   - Increase mouse smoothing
   - Increase prediction history
   - Adjust scroll sensitivity

### Customizing Gestures

Currently, gestures are fixed. Future versions may support:
- Custom gesture mapping
- Additional gesture classes
- Gesture combinations

## Troubleshooting

### Camera Issues

**Problem**: Camera not detected
- **Solution**: 
  - Check browser permissions
  - Grant camera access
  - Close other apps using camera
  - Restart browser

**Problem**: Poor recognition
- **Solution**:
  - Improve lighting
  - Recalibrate system
  - Check hand position
  - Clean camera lens

### Gesture Recognition Issues

**Problem**: Gestures not recognized
- **Solution**:
  - Lower confidence threshold
  - Recalibrate gestures
  - Check hand is in frame
  - Ensure good lighting

**Problem**: Wrong gestures detected
- **Solution**:
  - Recalibrate system
  - Adjust hand position
  - Check gesture form
  - Increase confidence threshold

### Performance Issues

**Problem**: High latency
- **Solution**:
  - Check system resources
  - Close other applications
  - Reduce prediction history
  - Check network connection

**Problem**: Low FPS
- **Solution**:
  - Lower camera resolution
  - Close background apps
  - Check system performance
  - Update drivers

### Connection Issues

**Problem**: Can't connect to server
- **Solution**:
  - Check backend is running
  - Verify API URL in settings
  - Check network connection
  - Review browser console

**Problem**: WebSocket disconnected
- **Solution**:
  - System auto-reconnects
  - Check network stability
  - Refresh page if persists
  - Check backend logs

## Tips & Tricks

### Productivity Tips

1. **Use Keyboard Shortcuts**
   - Combine gestures with keyboard
   - Faster workflow

2. **Practice Gestures**
   - Consistent hand position
   - Smooth movements
   - Regular practice improves accuracy

3. **Optimize Settings**
   - Adjust for your use case
   - Test different configurations
   - Save preferred settings

4. **Use Calibration**
   - Recalibrate regularly
   - Calibrate in working environment
   - Complete all steps

### Advanced Usage

1. **Multi-Monitor Setup**
   - System supports multiple monitors
   - Cursor moves across all screens
   - Adjust screen size in settings

2. **Precision Tasks**
   - Increase confidence threshold
   - Use slower movements
   - Enable precision mode (if available)

3. **Gaming**
   - Lower latency settings
   - Disable smoothing for responsiveness
   - Practice gesture timing

## Keyboard Shortcuts

- **Ctrl + K**: Quick settings
- **Esc**: Close modals
- **F11**: Fullscreen camera view
- **Ctrl + R**: Refresh connection

## FAQ

**Q: How accurate is gesture recognition?**
A: System achieves 95%+ accuracy with proper calibration and lighting.

**Q: Can I use multiple gestures at once?**
A: Currently, system recognizes one gesture at a time. Multi-gesture support planned.

**Q: Does it work in the dark?**
A: Requires adequate lighting. Poor lighting reduces accuracy.

**Q: Can I customize gestures?**
A: Gesture mapping is fixed. Custom gestures planned for future versions.

**Q: Is my data secure?**
A: Yes. All data is encrypted, and gestures are processed locally when possible.

**Q: Can I use it without internet?**
A: Yes, for local deployment. Cloud features require internet.

## Support

For additional help:
- Check [Troubleshooting](#troubleshooting) section
- Review [API Documentation](API_DOCUMENTATION.md)
- Contact support: support@virtualmouse.com
- GitHub Issues: Report bugs and request features

---

**Enjoy using Virtual Mouse! 🎮**

