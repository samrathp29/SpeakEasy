#!/bin/bash

# Get the directory where this script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

echo "🚀 Starting SpeakEasy..."

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
    python main.py
else
    echo "⚠️  Virtual environment (.venv) not found. Trying system python..."
    python3 main.py
fi

# Keep terminal open if it crashes
if [ $? -ne 0 ]; then
    echo ""
    echo "❌ SpeakEasy stopped unexpectedly."
    read -p "Press enter to close..."
fi
