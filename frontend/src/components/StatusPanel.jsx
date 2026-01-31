import { useState, useEffect } from 'react'
import { Wifi, WifiOff, Activity, AlertCircle, CheckCircle } from 'lucide-react'
import api from '../services/api'

export default function StatusPanel() {
  const [status, setStatus] = useState({
    api: 'checking',
    websocket: 'disconnected',
    camera: 'checking',
    fps: 0
  })

  useEffect(() => {
    checkApiStatus()
    const interval = setInterval(checkApiStatus, 5000)
    return () => clearInterval(interval)
  }, [])

  const checkApiStatus = async () => {
    try {
      await api.get('/config/public')
      setStatus(prev => ({ ...prev, api: 'connected' }))
    } catch (error) {
      setStatus(prev => ({ ...prev, api: 'disconnected' }))
    }
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'connected':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'disconnected':
        return <AlertCircle className="w-5 h-5 text-red-500" />
      default:
        return <Activity className="w-5 h-5 text-yellow-500 animate-pulse" />
    }
  }

  const getStatusText = (status) => {
    switch (status) {
      case 'connected':
        return 'Connected'
      case 'disconnected':
        return 'Disconnected'
      default:
        return 'Checking...'
    }
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">System Status</h3>
      
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            {getStatusIcon(status.api)}
            <span className="text-sm font-medium">API Server</span>
          </div>
          <span className={`text-sm ${
            status.api === 'connected' ? 'text-green-600' : 
            status.api === 'disconnected' ? 'text-red-600' : 
            'text-yellow-600'
          }`}>
            {getStatusText(status.api)}
          </span>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            {status.websocket === 'connected' ? 
              <Wifi className="w-5 h-5 text-green-500" /> : 
              <WifiOff className="w-5 h-5 text-red-500" />
            }
            <span className="text-sm font-medium">WebSocket</span>
          </div>
          <span className={`text-sm ${
            status.websocket === 'connected' ? 'text-green-600' : 'text-red-600'
          }`}>
            {status.websocket === 'connected' ? 'Connected' : 'Disconnected'}
          </span>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            {getStatusIcon(status.camera)}
            <span className="text-sm font-medium">Camera</span>
          </div>
          <span className={`text-sm ${
            status.camera === 'active' ? 'text-green-600' : 
            status.camera === 'inactive' ? 'text-red-600' : 
            'text-yellow-600'
          }`}>
            {status.camera === 'active' ? 'Active' : 
             status.camera === 'inactive' ? 'Inactive' : 
             'Checking...'}
          </span>
        </div>

        <div className="flex items-center justify-between pt-2 border-t">
          <span className="text-sm font-medium">FPS</span>
          <span className="text-sm font-semibold text-primary-600">
            {status.fps > 0 ? `${status.fps} fps` : '--'}
          </span>
        </div>
      </div>
    </div>
  )
}

