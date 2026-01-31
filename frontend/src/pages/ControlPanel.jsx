import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../services/api'
import websocketService from '../services/websocket'
import { Play, Square, Settings, MousePointer, Hand } from 'lucide-react'

export default function ControlPanel() {
  const [isActive, setIsActive] = useState(false)
  const [currentGesture, setCurrentGesture] = useState(null)
  const queryClient = useQueryClient()

  const { data: config } = useQuery({
    queryKey: ['config'],
    queryFn: async () => {
      const response = await api.get('/config/')
      return response.data
    }
  })

  const updateConfig = useMutation({
    mutationFn: async (newConfig) => {
      // Note: Update would require a PUT endpoint in the backend
      return newConfig
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['config'])
    }
  })

  useEffect(() => {
    if (isActive) {
      websocketService.connectGesture(
        (data) => {
          setCurrentGesture(data)
          
          // Execute cursor command if action is available
          if (data.action) {
            websocketService.sendCursor(data.action)
          }
        },
        (error) => {
          console.error('WebSocket error:', error)
        }
      )

      websocketService.connectCursor(
        (data) => {
          console.log('Cursor response:', data)
        },
        (error) => {
          console.error('Cursor WebSocket error:', error)
        }
      )
    } else {
      websocketService.disconnect()
    }

    return () => {
      if (!isActive) {
        websocketService.disconnect()
      }
    }
  }, [isActive])

  const handleToggle = () => {
    setIsActive(!isActive)
  }

  const testGesture = async (gestureId) => {
    try {
      const response = await api.post('/gestures/process', {
        gesture_id: gestureId,
        confidence: 0.95
      })
      setCurrentGesture(response.data)
    } catch (error) {
      console.error('Error testing gesture:', error)
    }
  }

  const testCursor = async (action, x, y) => {
    try {
      await api.post('/cursor/command', {
        action,
        x,
        y
      })
    } catch (error) {
      console.error('Error testing cursor:', error)
    }
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Control Panel</h1>
        <p className="text-gray-600 mt-2">Manage gesture control and cursor actions</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        <div className="lg:col-span-2 card">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold">Control Status</h2>
            <button
              onClick={handleToggle}
              className={`btn ${isActive ? 'btn-danger' : 'btn-primary'}`}
            >
              {isActive ? (
                <>
                  <Square className="w-4 h-4 mr-2" />
                  Stop Control
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 mr-2" />
                  Start Control
                </>
              )}
            </button>
          </div>

          <div className="space-y-4">
            <div className="p-4 bg-gray-50 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">Status</span>
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                  isActive ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {isActive ? 'Active' : 'Inactive'}
                </span>
              </div>
              {currentGesture && (
                <div className="mt-2">
                  <div className="text-sm text-gray-600">
                    Current Gesture: <span className="font-semibold">{currentGesture.gesture_name}</span>
                  </div>
                  <div className="text-sm text-gray-600">
                    Confidence: <span className="font-semibold">{(currentGesture.confidence * 100).toFixed(1)}%</span>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="card">
          <h2 className="text-xl font-semibold mb-4">Quick Actions</h2>
          <div className="space-y-2">
            <button
              onClick={() => testCursor('move', 100, 100)}
              className="btn btn-secondary w-full"
            >
              <MousePointer className="w-4 h-4 mr-2" />
              Test Move
            </button>
            <button
              onClick={() => testCursor('click', 100, 100)}
              className="btn btn-secondary w-full"
            >
              <Hand className="w-4 h-4 mr-2" />
              Test Click
            </button>
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Gesture Mapping</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { id: 0, name: 'Idle', action: 'No action' },
            { id: 1, name: 'Point', action: 'Move cursor' },
            { id: 2, name: 'Click', action: 'Left click' },
            { id: 3, name: 'Right Click', action: 'Right click' },
            { id: 4, name: 'Scroll Up', action: 'Scroll up' },
            { id: 5, name: 'Scroll Down', action: 'Scroll down' },
            { id: 6, name: 'Drag', action: 'Drag & drop' }
          ].map((gesture) => (
            <div
              key={gesture.id}
              className="p-4 border border-gray-200 rounded-lg hover:border-primary-300 transition-colors"
            >
              <div className="font-semibold text-gray-900">{gesture.name}</div>
              <div className="text-sm text-gray-600 mt-1">{gesture.action}</div>
              <button
                onClick={() => testGesture(gesture.id)}
                className="mt-3 text-sm text-primary-600 hover:text-primary-700"
              >
                Test →
              </button>
            </div>
          ))}
        </div>
      </div>

      {config && (
        <div className="card mt-6">
          <h2 className="text-xl font-semibold mb-4">Current Settings</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <div className="text-sm text-gray-600">Mouse Smoothing</div>
              <div className="text-lg font-semibold">{config.mouse_smoothing}</div>
            </div>
            <div>
              <div className="text-sm text-gray-600">Scroll Sensitivity</div>
              <div className="text-lg font-semibold">{config.scroll_sensitivity}</div>
            </div>
            <div>
              <div className="text-sm text-gray-600">Confidence Threshold</div>
              <div className="text-lg font-semibold">{(config.gesture_confidence_threshold * 100).toFixed(0)}%</div>
            </div>
            <div>
              <div className="text-sm text-gray-600">Click Hold Duration</div>
              <div className="text-lg font-semibold">{config.click_hold_duration}s</div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

