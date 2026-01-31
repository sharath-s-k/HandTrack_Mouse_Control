import { useState } from 'react'
import CameraViewComponent from '../components/CameraView'
import { Target, CheckCircle, AlertCircle } from 'lucide-react'

export default function Calibration() {
  const [calibrationStep, setCalibrationStep] = useState(0)
  const [calibrationData, setCalibrationData] = useState({
    handPosition: null,
    gestureRecognition: {},
    sensitivity: {}
  })

  const steps = [
    {
      title: 'Hand Position',
      description: 'Position your hand in the center of the frame',
      icon: Target
    },
    {
      title: 'Gesture Recognition',
      description: 'Perform each gesture to calibrate recognition',
      icon: CheckCircle
    },
    {
      title: 'Sensitivity',
      description: 'Adjust sensitivity for optimal performance',
      icon: AlertCircle
    }
  ]

  const gestures = [
    { id: 0, name: 'Idle' },
    { id: 1, name: 'Point' },
    { id: 2, name: 'Click' },
    { id: 3, name: 'Right Click' },
    { id: 4, name: 'Scroll Up' },
    { id: 5, name: 'Scroll Down' },
    { id: 6, name: 'Drag' }
  ]

  const handleNext = () => {
    if (calibrationStep < steps.length - 1) {
      setCalibrationStep(calibrationStep + 1)
    }
  }

  const handlePrevious = () => {
    if (calibrationStep > 0) {
      setCalibrationStep(calibrationStep - 1)
    }
  }

  const handleCalibrateGesture = (gestureId) => {
    setCalibrationData(prev => ({
      ...prev,
      gestureRecognition: {
        ...prev.gestureRecognition,
        [gestureId]: true
      }
    }))
  }

  const handleComplete = () => {
    alert('Calibration complete! Settings saved.')
    setCalibrationStep(0)
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Calibration</h1>
        <p className="text-gray-600 mt-2">Calibrate your gesture recognition system</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <div className="card">
            <CameraViewComponent />
          </div>
        </div>

        <div className="space-y-6">
          <div className="card">
            <h2 className="text-xl font-semibold mb-4">
              Step {calibrationStep + 1} of {steps.length}
            </h2>
            
            <div className="mb-6">
              {steps.map((step, index) => {
                const Icon = step.icon
                return (
                  <div
                    key={index}
                    className={`flex items-start mb-4 p-3 rounded-lg ${
                      index === calibrationStep
                        ? 'bg-primary-50 border-2 border-primary-500'
                        : index < calibrationStep
                        ? 'bg-green-50 border-2 border-green-500'
                        : 'bg-gray-50 border-2 border-gray-200'
                    }`}
                  >
                    <Icon className={`w-5 h-5 mr-3 mt-0.5 ${
                      index === calibrationStep
                        ? 'text-primary-600'
                        : index < calibrationStep
                        ? 'text-green-600'
                        : 'text-gray-400'
                    }`} />
                    <div>
                      <h3 className="font-semibold">{step.title}</h3>
                      <p className="text-sm text-gray-600">{step.description}</p>
                    </div>
                  </div>
                )
              })}
            </div>

            {calibrationStep === 1 && (
              <div className="space-y-2">
                <h3 className="font-semibold mb-3">Calibrate Gestures</h3>
                {gestures.map((gesture) => (
                  <button
                    key={gesture.id}
                    onClick={() => handleCalibrateGesture(gesture.id)}
                    className={`w-full text-left px-4 py-2 rounded-lg border transition-colors ${
                      calibrationData.gestureRecognition[gesture.id]
                        ? 'bg-green-50 border-green-500 text-green-700'
                        : 'bg-white border-gray-200 hover:border-primary-300'
                    }`}
                  >
                    {gesture.name}
                    {calibrationData.gestureRecognition[gesture.id] && (
                      <CheckCircle className="w-4 h-4 inline ml-2" />
                    )}
                  </button>
                ))}
              </div>
            )}

            <div className="flex justify-between mt-6">
              <button
                onClick={handlePrevious}
                disabled={calibrationStep === 0}
                className="btn btn-secondary"
              >
                Previous
              </button>
              {calibrationStep < steps.length - 1 ? (
                <button
                  onClick={handleNext}
                  className="btn btn-primary"
                >
                  Next
                </button>
              ) : (
                <button
                  onClick={handleComplete}
                  className="btn btn-primary"
                >
                  Complete
                </button>
              )}
            </div>
          </div>

          <div className="card">
            <h3 className="font-semibold mb-4">Calibration Progress</h3>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Hand Position</span>
                <span className={calibrationData.handPosition ? 'text-green-600' : 'text-gray-400'}>
                  {calibrationData.handPosition ? '✓' : '○'}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Gestures</span>
                <span className="text-primary-600">
                  {Object.keys(calibrationData.gestureRecognition).length} / {gestures.length}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Sensitivity</span>
                <span className={calibrationData.sensitivity ? 'text-green-600' : 'text-gray-400'}>
                  {calibrationData.sensitivity ? '✓' : '○'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

