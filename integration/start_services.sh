#!/bin/bash

# Start all services for Virtual Mouse system

echo "Starting Virtual Mouse Services..."

# Start AI Service
echo "Starting AI Service on port 8001..."
cd ai_service
python api_server.py &
AI_PID=$!
cd ..

# Wait for AI service to start
sleep 2

# Start Backend API
echo "Starting Backend API on port 8000..."
cd backend
python run.py &
BACKEND_PID=$!
cd ..

# Wait for backend to start
sleep 2

# Start Frontend
echo "Starting Frontend on port 3000..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo "All services started!"
echo "AI Service PID: $AI_PID"
echo "Backend API PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"

echo ""
echo "Services:"
echo "  - AI Service: http://localhost:8001"
echo "  - Backend API: http://localhost:8000"
echo "  - Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user interrupt
trap "kill $AI_PID $BACKEND_PID $FRONTEND_PID; exit" INT TERM
wait

