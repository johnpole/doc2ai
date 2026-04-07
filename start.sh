#!/bin/bash

# doc2ai - Premium Local Conversion Utility
# One-Click Setup & Launch Script

BASE_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$BASE_DIR"

echo "----------------------------------------------------"
echo "✨ doc2ai - Initializing Local Intelligence..."
echo "----------------------------------------------------"

# 1. Dependency Checks
command -v python3 >/dev/null 2>&1 || { echo "❌ python3 is required but not installed. Aborting."; exit 1; }
command -v node >/dev/null 2>&1 || { echo "❌ node is required but not installed. Aborting."; exit 1; }

# Optional binary warnings
command -v tesseract >/dev/null 2>&1 || echo "⚠️  Warning: Tesseract not found. Image OCR will be disabled."
command -v ffmpeg >/dev/null 2>&1 || echo "⚠️  Warning: FFmpeg not found. Audio/Video transcription will be disabled."

# 2. Python Environment
if [ ! -d ".venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate
echo "📦 Syncing Python dependencies..."
pip install -r requirements.txt

# 3. Frontend Setup
if [ ! -d "client/node_modules" ]; then
    echo "📦 Installing Frontend dependencies (Angular)..."
    cd client && npm install && cd ..
fi

# 4. Launch Services
echo "🚀 Launching doc2ai Dashboard..."
echo "----------------------------------------------------"
echo "🌐 UI:  http://localhost:4200"
echo "📡 API: http://localhost:8000"
echo "----------------------------------------------------"

# Cleanup on exit
cleanup() {
    echo "🛑 Stopping doc2ai services..."
    kill $(jobs -p)
    exit
}
trap cleanup SIGINT SIGTERM

# Start Backend
python3 api.py > backend.log 2>&1 &
BACKEND_PID=$!

# Start Frontend
cd client
npm start > ../frontend.log 2>&1 &
FRONTEND_PID=$!

wait
