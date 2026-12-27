#!/bin/bash

echo "Starting CloudVault..."

echo ""
echo "Step 1: Starting Docker services (PostgreSQL and MinIO)..."
docker-compose up -d

echo ""
echo "Step 2: Waiting for services to be ready..."
sleep 10

echo ""
echo "Step 3: Starting backend server..."
cd backend
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

echo ""
echo "Step 4: Starting frontend server..."
cd ../frontend
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi
npm run dev &
FRONTEND_PID=$!

echo ""
echo "CloudVault is starting..."
echo ""
echo "Services:"
echo "- Backend API: http://localhost:8000"
echo "- API Docs: http://localhost:8000/docs"
echo "- Frontend: http://localhost:5173"
echo "- MinIO Console: http://localhost:9001"
echo ""
echo "Press Ctrl+C to stop all services"

# Trap Ctrl+C to kill background processes
trap "kill $BACKEND_PID $FRONTEND_PID; docker-compose down; exit" INT TERM

# Wait for processes
wait
