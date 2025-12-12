#!/bin/bash

echo "========================================"
echo "Lexi - Legal Document Assistant"
echo "Backend Startup Script"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ".env file not found. Copying from .env.example..."
    cp .env.example .env
    echo ""
    echo "IMPORTANT: Please edit .env and add your API keys!"
    echo "- GEMINI_API_KEY: Get from https://makersuite.google.com/app/apikey"
    echo "- EXA_API_KEY: Get from https://exa.ai/ (optional)"
    echo ""
    read -p "Press Enter to continue..."
fi

# Install/update dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Failed to install dependencies"
    exit 1
fi

echo ""
echo "========================================"
echo "Starting backend server..."
echo "API will be available at: http://localhost:8000"
echo "Swagger docs at: http://localhost:8000/docs"
echo "========================================"
echo ""

# Start the server
python main.py
