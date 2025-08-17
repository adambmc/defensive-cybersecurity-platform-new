@echo off
echo ========================================
echo Defensive Cybersecurity Platform Startup
echo ========================================

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found. Please install Node.js 16 or higher.
    pause
    exit /b 1
)

echo.
echo Setting up Python virtual environment...
cd /d "%~dp0\..\backend"
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Setting up Node.js dependencies...
cd /d "%~dp0\..\frontend"
if not exist "node_modules" (
    echo Installing Node.js dependencies...
    npm install --package-lock-only 2>nul || npm install
)

echo.
echo Building frontend...
npm run build

echo.
echo ========================================
echo Starting Services...
echo ========================================

echo Starting backend API server...
cd /d "%~dp0\..\backend"
start "Backend API" cmd /k "venv\Scripts\activate.bat && python main.py"

echo Waiting for backend to start...
timeout /t 5 >nul

echo Starting frontend development server...
cd /d "%~dp0\..\frontend"
start "Frontend" cmd /k "npm run start"

echo.
echo ========================================
echo Services Started Successfully!
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo Frontend Dashboard: http://localhost:3000
echo.
echo Press any key to open the dashboard in your browser...
pause >nul

start http://localhost:3000

echo.
echo Platform is running! Press Ctrl+C in each window to stop the services.
pause