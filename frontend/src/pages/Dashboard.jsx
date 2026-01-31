import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../services/api'
import StatusPanel from '../components/StatusPanel'
import GestureVisualization from '../components/GestureVisualization'
import CursorPreview from '../components/CursorPreview'
import { Activity, TrendingUp, MousePointer, Hand } from 'lucide-react'

export default function Dashboard() {
  const [gesture, setGesture] = useState({ gesture_id: 0, confidence: 0 })
  const [cursorPos, setCursorPos] = useState({ x: 0, y: 0 })
  const [fps, setFps] = useState(0)

  const { data: config } = useQuery({
    queryKey: ['config'],
    queryFn: async () => {
      const response = await api.get('/config/')
      return response.data
    }
  })

  const { data: logs } = useQuery({
    queryKey: ['gesture-logs'],
    queryFn: async () => {
      const response = await api.get('/gestures/logs?limit=10')
      return response.data
    }
  })

  useEffect(() => {
    let frameCount = 0
    let lastTime = Date.now()
    
    const interval = setInterval(() => {
      frameCount++
      const now = Date.now()
      if (now - lastTime >= 1000) {
        setFps(frameCount)
        frameCount = 0
        lastTime = now
      }
    }, 100)

    return () => clearInterval(interval)
  }, [])

  const stats = [
    {
      name: 'Active Sessions',
      value: '1',
      icon: Activity,
      color: 'text-blue-600'
    },
    {
      name: 'Gestures Processed',
      value: logs?.length || '0',
      icon: Hand,
      color: 'text-green-600'
    },
    {
      name: 'FPS',
      value: fps,
      icon: TrendingUp,
      color: 'text-purple-600'
    },
    {
      name: 'Confidence',
      value: `${(gesture.confidence * 100).toFixed(0)}%`,
      icon: MousePointer,
      color: 'text-yellow-600'
    }
  ]

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Monitor your gesture control system</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat) => {
          const Icon = stat.icon
          return (
            <div key={stat.name} className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">{stat.name}</p>
                  <p className="text-2xl font-bold mt-2">{stat.value}</p>
                </div>
                <Icon className={`w-8 h-8 ${stat.color}`} />
              </div>
            </div>
          )
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <GestureVisualization
          gesture={gesture.gesture_id}
          confidence={gesture.confidence}
          landmarks={null}
        />
        <CursorPreview
          position={cursorPos}
          action="move"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <StatusPanel />
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Recent Gestures</h3>
          <div className="space-y-2">
            {logs && logs.length > 0 ? (
              logs.map((log) => (
                <div key={log.id} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                  <div>
                    <span className="font-medium">{log.gesture_name}</span>
                    <span className="text-sm text-gray-500 ml-2">
                      {(log.confidence * 100).toFixed(1)}%
                    </span>
                  </div>
                  <span className="text-xs text-gray-400">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </span>
                </div>
              ))
            ) : (
              <p className="text-gray-500 text-center py-4">No gestures recorded yet</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

