@echo off
REM SmartPharma Quick Start Script for Windows

echo.
echo 🚀 SmartPharma Quick Start
echo ==========================
echo.

REM Check if .env exists
if not exist ".env" (
    echo ⚠️  .env file not found, creating from .env.example...
    copy .env.example .env
    echo ✅ .env created. Please review and update if needed.
    echo.
)

REM Ask user for setup mode
echo Choose setup mode:
echo 1) Docker (recommended)
echo 2) Local development
echo.
set /p choice="Enter choice (1 or 2): "

if "%choice%"=="1" (
    echo.
    echo Starting with Docker Compose...
    docker-compose up -d
    
    timeout /t 5 /nobreak
    
    echo.
    echo Running database migrations...
    docker-compose exec -T backend python -m alembic upgrade head
    
    echo.
    echo ✅ Services started successfully!
    echo.
    echo Access points:
    echo   Frontend:  http://localhost:5173
    echo   Backend:   http://localhost:8000
    echo   API Docs:  http://localhost:8000/docs
    echo.
    echo View logs with: docker-compose logs -f
    echo.

) else if "%choice%"=="2" (
    echo.
    echo Local development setup...
    echo.
    
    REM Backend setup
    echo Setting up backend...
    cd backend
    
    if not exist "venv" (
        echo Creating virtual environment...
        python -m venv venv
    )
    
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    
    echo ✅ Backend dependencies installed
    echo.
    
    REM Frontend setup
    cd ..\frontend
    echo Setting up frontend...
    call npm install
    echo ✅ Frontend dependencies installed
    echo.
    
    cd ..
    echo ✅ Setup complete!
    echo.
    echo Next steps (in separate terminals):
    echo 1. Backend: cd backend ^&^& venv\Scripts\activate.bat ^&^& python -m uvicorn app.main:app --reload
    echo 2. Frontend: cd frontend ^&^& npm run dev
    echo.
    
) else (
    echo Invalid choice
    exit /b 1
)

echo For more information, see SETUP_GUIDE.md
echo.
pause
