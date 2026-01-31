import { useEffect, useRef } from 'react'

const GESTURE_NAMES = {
  0: 'Idle',
  1: 'Point',
  2: 'Click',
  3: 'Right Click',
  4: 'Scroll Up',
  5: 'Scroll Down',
  6: 'Drag'
}

const GESTURE_COLORS = {
  0: 'bg-gray-400',
  1: 'bg-blue-500',
  2: 'bg-green-500',
  3: 'bg-yellow-500',
  4: 'bg-purple-500',
  5: 'bg-pink-500',
  6: 'bg-red-500'
}

export default function GestureVisualization({ gesture, confidence, landmarks }) {
  const canvasRef = useRef(null)

  useEffect(() => {
    if (!landmarks || landmarks.length < 63) return

    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    canvas.width = 400
    canvas.height = 400

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    // Draw hand landmarks
    const points = []
    for (let i = 0; i < 21; i++) {
      const x = landmarks[i * 3] * canvas.width
      const y = landmarks[i * 3 + 1] * canvas.height
      points.push({ x, y })
    }

    // Draw connections
    const connections = [
      [0, 1], [1, 2], [2, 3], [3, 4], // Thumb
      [0, 5], [5, 6], [6, 7], [7, 8], // Index
      [0, 9], [9, 10], [10, 11], [11, 12], // Middle
      [0, 13], [13, 14], [14, 15], [15, 16], // Ring
      [0, 17], [17, 18], [18, 19], [19, 20], // Pinky
      [5, 9], [9, 13], [13, 17] // Palm
    ]

    ctx.strokeStyle = '#3b82f6'
    ctx.lineWidth = 2
    connections.forEach(([start, end]) => {
      ctx.beginPath()
      ctx.moveTo(points[start].x, points[start].y)
      ctx.lineTo(points[end].x, points[end].y)
      ctx.stroke()
    })

    // Draw points
    points.forEach((point, i) => {
      ctx.fillStyle = i === 0 ? '#ef4444' : '#3b82f6'
      ctx.beginPath()
      ctx.arc(point.x, point.y, 4, 0, 2 * Math.PI)
      ctx.fill()
    })
  }, [landmarks])

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Gesture Recognition</h3>
      
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className={`w-4 h-4 rounded-full ${GESTURE_COLORS[gesture] || 'bg-gray-400'}`}></div>
          <span className="text-2xl font-bold">
            {GESTURE_NAMES[gesture] || 'Unknown'}
          </span>
        </div>
        <div className="text-right">
          <div className="text-sm text-gray-500">Confidence</div>
          <div className="text-lg font-semibold">
            {(confidence * 100).toFixed(1)}%
          </div>
        </div>
      </div>

      <div className="w-full bg-gray-200 rounded-full h-2 mb-4">
        <div
          className={`h-2 rounded-full transition-all ${GESTURE_COLORS[gesture] || 'bg-gray-400'}`}
          style={{ width: `${confidence * 100}%` }}
        ></div>
      </div>

      {landmarks && landmarks.length >= 63 && (
        <div className="mt-4">
          <canvas
            ref={canvasRef}
            className="w-full border border-gray-200 rounded-lg"
          />
        </div>
      )}
    </div>
  )
}

