#!/bin/bash

# Cron Job Setup Script for Health Monitor
# This script sets up a cron job to run the health monitor every hour

echo "=========================================="
echo "Health Monitor Cron Job Setup"
echo "=========================================="
echo ""

# Get the absolute path to the project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MONITOR_SCRIPT="$PROJECT_DIR/scripts/monitor.py"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python3"

echo "Project directory: $PROJECT_DIR"
echo "Monitor script: $MONITOR_SCRIPT"
echo "Python interpreter: $VENV_PYTHON"
echo ""

# Check if virtual environment exists
if [ ! -f "$VENV_PYTHON" ]; then
    echo "Error: Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Check if monitor script exists
if [ ! -f "$MONITOR_SCRIPT" ]; then
    echo "Error: Monitor script not found at $MONITOR_SCRIPT"
    exit 1
fi

# Create cron job entry
CRON_JOB="0 * * * * cd $PROJECT_DIR && $VENV_PYTHON $MONITOR_SCRIPT >> $PROJECT_DIR/logs/cron.log 2>&1"

echo "Cron job to be added:"
echo "$CRON_JOB"
echo ""

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "$MONITOR_SCRIPT"; then
    echo "Warning: A cron job for this monitor already exists."
    read -p "Do you want to replace it? (y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled."
        exit 0
    fi
    # Remove existing cron job
    crontab -l 2>/dev/null | grep -v "$MONITOR_SCRIPT" | crontab -
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

if [ $? -eq 0 ]; then
    echo "✓ Cron job added successfully!"
    echo ""
    echo "The health monitor will now run every hour at minute 0."
    echo ""
    echo "To view your cron jobs: crontab -l"
    echo "To edit your cron jobs: crontab -e"
    echo "To remove this cron job: crontab -e (and delete the line)"
    echo ""
    echo "Cron job schedule options:"
    echo "  Every hour:        0 * * * *"
    echo "  Every 30 minutes:  */30 * * * *"
    echo "  Every 15 minutes:  */15 * * * *"
    echo "  Every day at 9am:  0 9 * * *"
    echo ""
else
    echo "Error: Failed to add cron job"
    exit 1
fi

echo "=========================================="
echo "Cron Setup Complete!"
echo "=========================================="

# Made with Bob
