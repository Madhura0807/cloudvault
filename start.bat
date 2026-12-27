@echo off
echo Starting CloudVault...

echo.
echo Step 1: Starting Docker services (PostgreSQL and MinIO)...
docker-compose up -d

echo.
echo Step 2: Waiting for services to be ready...
timeout /t 10 /nobreak

echo.
echo Step 3: Starting backend server...
cd backend
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt
start cmd /k "uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

echo.
echo Step 4: Starting frontend server...
cd ..\frontend
if not exist node_modules (
    echo Installing frontend dependencies...
    call npm install
)
start cmd /k "npm run dev"

echo.
echo CloudVault is starting...
echo.
echo Services:
echo - Backend API: http://localhost:8000
echo - API Docs: http://localhost:8000/docs
echo - Frontend: http://localhost:5173
echo - MinIO Console: http://localhost:9001
echo.
echo Press any key to close this window...
pause
