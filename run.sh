#!/bin/bash
# run.sh - Script to run the Log Signal Validator

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to the project directory
cd "$SCRIPT_DIR" || exit 1

# Activate the virtual environment
if [ -f ".venv/bin/activate" ]; then
    echo "Activating virtual environment..."
    source .venv/bin/activate
else
    echo "Virtual environment not found at .venv/bin/activate"
    echo "Please make sure you've set up the virtual environment first."
    echo "You can do this by running:"
    echo "  python3 -m venv .venv"
    echo "  source .venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# Run the application
echo "Starting Log Signal Validator..."
python launch.py

# Check if the application ran successfully
if [ $? -ne 0 ]; then
    echo "Error: Failed to start the application"
    echo "Press Enter to exit..."
    read -r
    exit 1
fi
