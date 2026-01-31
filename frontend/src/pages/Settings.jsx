import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../services/api'
import { Save, RotateCcw } from 'lucide-react'

export default function Settings() {
  const queryClient = useQueryClient()
  const [localConfig, setLocalConfig] = useState(null)

  const { data: config, isLoading } = useQuery({
    queryKey: ['config'],
    queryFn: async () => {
      const response = await api.get('/config/')
      return response.data
    },
    onSuccess: (data) => {
      setLocalConfig(data)
    }
  })

  const updateConfig = useMutation({
    mutationFn: async (newConfig) => {
      // Note: This would require a PUT endpoint in the backend
      // For now, we'll just update local state
      return newConfig
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['config'])
      alert('Settings saved! (Note: Backend update endpoint needed)')
    }
  })

  const handleChange = (key, value) => {
    setLocalConfig(prev => ({
      ...prev,
      [key]: value
    }))
  }

  const handleSave = () => {
    if (localConfig) {
      updateConfig.mutate(localConfig)
    }
  }

  const handleReset = () => {
    if (config) {
      setLocalConfig(config)
    }
  }

  if (isLoading || !localConfig) {
    return <div>Loading...</div>
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-600 mt-2">Configure gesture recognition and cursor control</p>
      </div>

      <div className="max-w-4xl space-y-6">
        <div className="card">
          <h2 className="text-xl font-semibold mb-6">Mouse Control</h2>
          
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Mouse Smoothing ({localConfig.mouse_smoothing})
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.1"
                value={localConfig.mouse_smoothing}
                onChange={(e) => handleChange('mouse_smoothing', parseFloat(e.target.value))}
                className="w-full"
              />
              <p className="text-xs text-gray-500 mt-1">
                Higher values provide smoother cursor movement
              </p>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Scroll Sensitivity ({localConfig.scroll_sensitivity})
              </label>
              <input
                type="number"
                min="1"
                max="10"
                value={localConfig.scroll_sensitivity}
                onChange={(e) => handleChange('scroll_sensitivity', parseInt(e.target.value))}
                className="input"
              />
              <p className="text-xs text-gray-500 mt-1">
                Pixels to scroll per gesture
              </p>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Click Hold Duration ({localConfig.click_hold_duration}s)
              </label>
              <input
                type="number"
                min="0.1"
                max="2"
                step="0.1"
                value={localConfig.click_hold_duration}
                onChange={(e) => handleChange('click_hold_duration', parseFloat(e.target.value))}
                className="input"
              />
              <p className="text-xs text-gray-500 mt-1">
                Seconds to hold gesture before clicking
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <h2 className="text-xl font-semibold mb-6">Gesture Recognition</h2>
          
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Confidence Threshold ({(localConfig.gesture_confidence_threshold * 100).toFixed(0)}%)
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.05"
                value={localConfig.gesture_confidence_threshold}
                onChange={(e) => handleChange('gesture_confidence_threshold', parseFloat(e.target.value))}
                className="w-full"
              />
              <p className="text-xs text-gray-500 mt-1">
                Minimum confidence required to execute gesture
              </p>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Prediction History Size ({localConfig.prediction_history_size})
              </label>
              <input
                type="number"
                min="1"
                max="10"
                value={localConfig.prediction_history_size}
                onChange={(e) => handleChange('prediction_history_size', parseInt(e.target.value))}
                className="input"
              />
              <p className="text-xs text-gray-500 mt-1">
                Number of frames to consider for smoothing
              </p>
            </div>
          </div>
        </div>

        <div className="flex justify-end space-x-4">
          <button
            onClick={handleReset}
            className="btn btn-secondary"
          >
            <RotateCcw className="w-4 h-4 mr-2" />
            Reset
          </button>
          <button
            onClick={handleSave}
            className="btn btn-primary"
          >
            <Save className="w-4 h-4 mr-2" />
            Save Settings
          </button>
        </div>
      </div>
    </div>
  )
}

