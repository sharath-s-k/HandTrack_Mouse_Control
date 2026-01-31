class WebSocketService {
  constructor() {
    this.gestureWs = null
    this.cursorWs = null
    this.reconnectAttempts = 0
    this.maxReconnectAttempts = 5
  }

  connectGesture(onMessage, onError) {
    const wsUrl = `ws://localhost:8000/api/v1/gestures/ws`
    this.gestureWs = new WebSocket(wsUrl)

    this.gestureWs.onopen = () => {
      console.log('Gesture WebSocket connected')
      this.reconnectAttempts = 0
    }

    this.gestureWs.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        onMessage(data)
      } catch (error) {
        console.error('Error parsing WebSocket message:', error)
      }
    }

    this.gestureWs.onerror = (error) => {
      console.error('Gesture WebSocket error:', error)
      onError?.(error)
    }

    this.gestureWs.onclose = () => {
      console.log('Gesture WebSocket closed')
      this.reconnectGesture(onMessage, onError)
    }
  }

  connectCursor(onMessage, onError) {
    const wsUrl = `ws://localhost:8000/api/v1/cursor/ws`
    this.cursorWs = new WebSocket(wsUrl)

    this.cursorWs.onopen = () => {
      console.log('Cursor WebSocket connected')
      this.reconnectAttempts = 0
    }

    this.cursorWs.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        onMessage(data)
      } catch (error) {
        console.error('Error parsing WebSocket message:', error)
      }
    }

    this.cursorWs.onerror = (error) => {
      console.error('Cursor WebSocket error:', error)
      onError?.(error)
    }

    this.cursorWs.onclose = () => {
      console.log('Cursor WebSocket closed')
      this.reconnectCursor(onMessage, onError)
    }
  }

  reconnectGesture(onMessage, onError) {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      setTimeout(() => {
        console.log(`Reconnecting gesture WebSocket (attempt ${this.reconnectAttempts})...`)
        this.connectGesture(onMessage, onError)
      }, 1000 * this.reconnectAttempts)
    }
  }

  reconnectCursor(onMessage, onError) {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      setTimeout(() => {
        console.log(`Reconnecting cursor WebSocket (attempt ${this.reconnectAttempts})...`)
        this.connectCursor(onMessage, onError)
      }, 1000 * this.reconnectAttempts)
    }
  }

  sendGesture(data) {
    if (this.gestureWs && this.gestureWs.readyState === WebSocket.OPEN) {
      this.gestureWs.send(JSON.stringify(data))
    }
  }

  sendCursor(data) {
    if (this.cursorWs && this.cursorWs.readyState === WebSocket.OPEN) {
      this.cursorWs.send(JSON.stringify(data))
    }
  }

  disconnect() {
    if (this.gestureWs) {
      this.gestureWs.close()
      this.gestureWs = null
    }
    if (this.cursorWs) {
      this.cursorWs.close()
      this.cursorWs = null
    }
  }
}

export default new WebSocketService()

