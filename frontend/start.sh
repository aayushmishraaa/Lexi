#!/bin/bash

echo "========================================"
echo "Lexi - Legal Document Assistant"
echo "Frontend Startup Script"
echo "========================================"
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "node_modules not found. Installing dependencies..."
    npm install
    if [ $? -ne 0 ]; then
        echo "Failed to install dependencies"
        exit 1
    fi
fi

echo ""
echo "========================================"
echo "Starting frontend development server..."
echo "Application will be available at: http://localhost:3000"
echo "========================================"
echo ""

# Start the development server
npm run dev
