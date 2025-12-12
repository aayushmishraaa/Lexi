@echo off
echo ========================================
echo Lexi - Legal Document Assistant
echo Frontend Startup Script
echo ========================================
echo.

REM Check if node_modules exists
if not exist "node_modules\" (
    echo node_modules not found. Installing dependencies...
    call npm install
    if errorlevel 1 (
        echo Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo Starting frontend development server...
echo Application will be available at: http://localhost:3000
echo ========================================
echo.

REM Start the development server
call npm run dev

pause
