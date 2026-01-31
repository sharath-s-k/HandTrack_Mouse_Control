import { useEffect, useState } from 'react'
import { MousePointer } from 'lucide-react'

export default function CursorPreview({ position, action }) {
  const [cursorPos, setCursorPos] = useState({ x: 0, y: 0 })

  useEffect(() => {
    if (position) {
      setCursorPos(position)
    }
  }, [position])

  const actionColors = {
    move: 'text-blue-500',
    click: 'text-green-500',
    right_click: 'text-yellow-500',
    scroll: 'text-purple-500',
    drag: 'text-red-500',
    idle: 'text-gray-400'
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Cursor Preview</h3>
      
      <div className="relative bg-gray-100 rounded-lg h-64 mb-4 overflow-hidden">
        <div
          className="absolute transition-all duration-100"
          style={{
            left: `${(cursorPos.x / window.screen.width) * 100}%`,
            top: `${(cursorPos.y / window.screen.height) * 100}%`,
            transform: 'translate(-50%, -50%)'
          }}
        >
          <MousePointer 
            className={`w-8 h-8 ${actionColors[action] || actionColors.idle}`}
          />
        </div>
        
        <div className="absolute bottom-2 left-2 text-xs text-gray-500">
          Screen: {window.screen.width} × {window.screen.height}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <div className="text-sm text-gray-500">X Position</div>
          <div className="text-lg font-semibold">{Math.round(cursorPos.x)}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Y Position</div>
          <div className="text-lg font-semibold">{Math.round(cursorPos.y)}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Action</div>
          <div className="text-lg font-semibold capitalize">{action || 'idle'}</div>
        </div>
        <div>
          <div className="text-sm text-gray-500">Status</div>
          <div className="text-lg font-semibold text-green-600">Active</div>
        </div>
      </div>
    </div>
  )
}

