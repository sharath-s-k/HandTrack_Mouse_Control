import { useState, useEffect, useRef } from 'react'
import CameraViewComponent from '../components/CameraView'
import GestureVisualization from '../components/GestureVisualization'
import CursorPreview from '../components/CursorPreview'
import websocketService from '../services/websocket'
import api from '../services/api'

export default function CameraView() {
  const [gesture, setGesture] = useState({ gesture_id: 0, confidence: 0, landmarks: null })
  const [cursorPos, setCursorPos] = useState({ x: 0, y: 0 })
  const [action, setAction] = useState('idle')
  const [fps, setFps] = useState(0)
  const frameCountRef = useRef(0)
  const lastTimeRef = useRef(Date.now())

  useEffect(() => {
    // Connect WebSocket for gestures
    websocketService.connectGesture(
      (data) => {
        setGesture({
          gesture_id: data.gesture_id,
          confidence: data.confidence,
          landmarks: data.landmarks
        })
        
        if (data.action) {
          setAction(data.action.action)
          
          // Update cursor position if action is move
          if (data.action.action === 'move' && data.action.x && data.action.y) {
            setCursorPos({ x: data.action.x, y: data.action.y })
          }
        }

        // FPS calculation
        frameCountRef.current++
        const now = Date.now()
        if (now - lastTimeRef.current >= 1000) {
          setFps(frameCountRef.current)
          frameCountRef.current = 0
          lastTimeRef.current = now
        }
      },
      (error) => {
        console.error('WebSocket error:', error)
      }
    )

    return () => {
      websocketService.disconnect()
    }
  }, [])

  const handleFrame = (canvas) => {
    // Convert canvas to JPEG and send to backend for processing
    if (!websocketService.gestureWs || websocketService.gestureWs.readyState !== WebSocket.OPEN) {
      return
    }

    canvas.toBlob((blob) => {
      const reader = new FileReader()
      reader.onload = (event) => {
        // Send frame data as base64
        try {
          websocketService.sendGesture({
            type: 'frame',
            data: event.target.result // base64 string
          })
        } catch (error) {
          console.error('Error sending frame:', error)
        }
      }
      reader.readAsDataURL(blob)
    }, 'image/jpeg', 0.8)
  }

  const handleLandmarksUpdate = (landmarks) => {
    // Landmarks will be drawn on canvas
  }

  const sendGesture = (gestureData) => {
    websocketService.sendGesture({
      gesture_id: gestureData.gesture_id,
      confidence: gestureData.confidence,
      landmarks: gestureData.landmarks
    })
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Camera View</h1>
        <p className="text-gray-600 mt-2">Live camera feed with gesture recognition</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        <div className="lg:col-span-2">
          <CameraViewComponent onFrame={handleFrame} onLandmarks={handleLandmarksUpdate} />
        </div>
        <div className="space-y-6">
          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Performance</h3>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-600">FPS</span>
                <span className="font-semibold">{fps} fps</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Latency</span>
                <span className="font-semibold">~33ms</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Status</span>
                <span className="font-semibold text-green-600">Active</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GestureVisualization
          gesture={gesture.gesture_id}
          confidence={gesture.confidence}
          landmarks={gesture.landmarks}
        />
        <CursorPreview
          position={cursorPos}
          action={action}
        />
      </div>
    </div>
  )
}

