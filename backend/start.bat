@echo off
echo ========================================
echo Lexi - Legal Document Assistant
echo Backend Startup Script
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found. Creating...
    python -m venv venv
    if errorlevel 1 (
        echo Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

REM Check if .env exists
if not exist ".env" (
    echo .env file not found. Copying from .env.example...
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit .env and add your API keys!
    echo - GEMINI_API_KEY: Get from https://makersuite.google.com/app/apikey
    echo - EXA_API_KEY: Get from https://exa.ai/ (optional)
    echo.
    pause
)

REM Install/update dependencies
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ========================================
echo Starting backend server...
echo API will be available at: http://localhost:8000
echo Swagger docs at: http://localhost:8000/docs
echo ========================================
echo.

REM Start the server
python main.py

pause
