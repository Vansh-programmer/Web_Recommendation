#!/bin/bash

# PC Recommendation System Startup Script
# This script starts the Flask application with proper MySQL database access

echo " Starting PC Recommendation System..."
echo ""

# Navigate to the project directory
cd /home/vansh/Desktop/PC_Rec/Web-Devlopment-main/Web_Recommendation
# Check if MySQL is running
echo " Checking MySQL service..."
sudo service mysql status > /dev/null 2>&1

if [ $? -ne 0 ]; then
    echo "MySQL service not running. Starting MySQL..."
    sudo service mysql start
    sleep 2
fi

echo "✓ MySQL service is running"
echo ""

# Run the Flask app with proper Python environment
echo " Starting Flask application..."
echo " Server will be available at http://localhost:5000"
echo "  Press CTRL+C to stop the server"
echo ""

sudo /home/vansh/Documents/Web-Devlopment/.venv/bin/python /home/vansh/Documents/Web-Devlopment/Web_Recommendation/app.py
