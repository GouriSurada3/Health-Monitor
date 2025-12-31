#!/bin/bash

# Health Monitor Setup Script
# This script sets up the health monitoring system

echo "=========================================="
echo "Health Monitor Setup"
echo "=========================================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "Error: Failed to create virtual environment"
    exit 1
fi

echo "✓ Virtual environment created"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed"
echo ""

# Make monitor script executable
chmod +x scripts/monitor.py

echo "✓ Monitor script made executable"
echo ""

# Create logs directory if it doesn't exist
mkdir -p logs

echo "✓ Logs directory created"
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit config/config.json with your service endpoints and email settings"
echo "2. Test the monitor: python3 scripts/monitor.py"
echo "3. Set up cron job: bash setup_cron.sh"
echo ""

# Made with Bob
