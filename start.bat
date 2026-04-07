@echo off
setlocal

:: doc2ai - Premium Local Conversion Utility
:: Windows One-Click Setup & Launch Script

set "BASE_DIR=%~dp0"
cd /d "%BASE_DIR%"

echo ----------------------------------------------------
echo ✨ doc2ai - Initializing Local Intelligence (Windows)...
echo ----------------------------------------------------

:: 1. Dependency Checks
python --version >nul 2>&1 || (echo ❌ python is required but not installed. Aborting. & pause & exit /b 1)
node -v >nul 2>&1 || (echo ❌ node is required but not installed. Aborting. & pause & exit /b 1)

:: 2. Python Environment
if not exist ".venv" (
    echo 📦 Creating Python virtual environment...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)

:: 3. Frontend Setup
if not exist "client\node_modules" (
    echo 📦 Installing Frontend dependencies (Angular)...
    cd client && npm install && cd ..
)

:: 4. Launch Services
echo 🚀 Launching doc2ai Dashboard...
echo ----------------------------------------------------
echo 🌐 UI:  http://localhost:4200
echo 📡 API: http://localhost:8000
echo ----------------------------------------------------

:: Start Backend (Hidden Window)
start /b python api.py > backend.log 2>&1

:: Start Frontend
cd client
npm start > ..\frontend.log 2>&1

pause
