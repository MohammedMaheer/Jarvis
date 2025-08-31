#!/bin/bash

echo "Setting up JARVIS for macOS..."

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "Homebrew not found. Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Install system dependencies
echo "Installing system dependencies..."
brew install tesseract
brew install portaudio
brew install ffmpeg

# Install Python packages
echo "Installing Python packages..."
pip install -r requirements.txt

echo "Setup complete!"
echo ""
echo "Note: If you encounter issues with:"
echo "1. PyAudio - Run: brew install portaudio"
echo "2. Tesseract OCR - Run: brew install tesseract"
echo "3. Speech Recognition - Make sure your microphone permissions are enabled"
echo ""
echo "To run JARVIS: python jarvis.py"
