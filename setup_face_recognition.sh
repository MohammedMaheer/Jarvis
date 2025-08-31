#!/bin/bash

# Face Recognition Setup Script for JARVIS on macOS
# This script helps set up the face recognition system

echo "🤖 JARVIS Face Recognition Setup"
echo "================================"

# Check if we're in the correct directory
if [ ! -f "jarvis.py" ]; then
    echo "❌ Error: Please run this script from the JARVIS project directory"
    exit 1
fi

# Create Face-Recognition directory structure if it doesn't exist
echo "📁 Setting up directory structure..."
mkdir -p Face-Recognition/samples
mkdir -p Face-Recognition/trainer

# Check if haarcascade file exists, if not try to copy it
echo "🔍 Checking for Haar cascade file..."
if [ ! -f "Face-Recognition/haarcascade_frontalface_default.xml" ]; then
    echo "📥 Downloading Haar cascade file..."
    
    # Try to find it in OpenCV installation
    python3 -c "
import cv2
import shutil
import os
cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
if os.path.exists(cascade_path):
    shutil.copy2(cascade_path, 'Face-Recognition/haarcascade_frontalface_default.xml')
    print('✅ Haar cascade file copied successfully')
else:
    print('❌ Could not find Haar cascade file in OpenCV installation')
"
    
    # If that didn't work, download it
    if [ ! -f "Face-Recognition/haarcascade_frontalface_default.xml" ]; then
        echo "📥 Downloading from OpenCV repository..."
        curl -o Face-Recognition/haarcascade_frontalface_default.xml \
        https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml
    fi
fi

# Install required packages
echo "📦 Installing required packages..."
pip3 install opencv-contrib-python numpy pillow

# Check if camera is available
echo "📷 Checking camera availability..."
python3 -c "
import cv2
try:
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        print('✅ Camera is available')
        cap.release()
    else:
        print('❌ Camera not found or not accessible')
        print('Please check camera permissions in System Preferences > Security & Privacy > Camera')
except Exception as e:
    print(f'❌ Camera test failed: {e}')
"

echo ""
echo "🎯 Face Recognition Setup Guide"
echo "================================"
echo ""
echo "To set up face recognition:"
echo ""
echo "1. Run sample collection:"
echo "   cd Face-Recognition"
echo "   python3 'Sample generator.py'"
echo "   - Enter a unique ID (e.g., 1, 2, 3...)"
echo "   - Enter your name"
echo "   - Look at the camera for 30 samples"
echo ""
echo "2. Train the model:"
echo "   python3 'Model Trainer.py'"
echo "   - This creates the recognition model"
echo ""
echo "3. Test recognition (optional):"
echo "   python3 'Face recognition.py'"
echo "   - This opens a window showing recognition results"
echo ""
echo "4. Run JARVIS with face recognition:"
echo "   cd .."
echo "   python3 jarvis.py"
echo ""
echo "📝 Face Recognition Commands in JARVIS:"
echo "- 'recognize me' or 'who am i' - Identify current user"
echo "- 'who is here' or 'scan faces' - Check for known people"
echo "- 'train face recognition' - Get setup instructions"
echo ""
echo "🎭 Tips for better recognition:"
echo "- Collect samples in good lighting"
echo "- Look directly at camera during collection"
echo "- Keep face centered in frame"
echo "- Collect samples from different angles"
echo "- Use consistent lighting conditions"
echo ""
echo "✅ Setup complete! Follow the steps above to train your face model."
