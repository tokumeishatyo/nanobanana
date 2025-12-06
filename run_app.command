#!/bin/bash

# Navigate to the script's directory
cd "$(dirname "$0")"

# Function to find a suitable python
find_python() {
    if command -v /opt/homebrew/bin/python3 &> /dev/null; then
        echo "/opt/homebrew/bin/python3"
    elif command -v /usr/local/bin/python3 &> /dev/null; then
        echo "/usr/local/bin/python3"
    elif command -v python3 &> /dev/null; then
        echo "python3"
    else
        echo ""
    fi
}

PYTHON_CMD=$(find_python)

if [ -z "$PYTHON_CMD" ]; then
    echo "Error: Python 3 not found."
    exit 1
fi

echo "Using Python: $PYTHON_CMD"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment (.venv)..."
    $PYTHON_CMD -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip to suppress warnings and ensure best compatibility
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies inside the virtual environment
echo "Installing/Updating dependencies..."
pip install -r app/requirements.txt

# Run application
echo "Starting NanoBanana Studio..."
python app/main.py

# Check exit code
if [ $? -ne 0 ]; then
    echo ""
    echo "----------------------------------------------------------------"
    echo "APP CRASHED?"
    echo "If you saw an error like 'Abort trap: 6' or 'macOS ... required', "
    echo "it is likely because you are using the standard macOS System Python."
    echo ""
    echo "RESOLUTION:"
    echo "Please install a newer version of Python (e.g. 3.11 or 3.12)."
    echo "Recommended: Install via Homebrew ('brew install python') or from python.org."
    echo "After installing, delete the '.venv' folder and run this script again."
    echo "----------------------------------------------------------------"
fi
