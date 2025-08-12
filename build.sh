#!/bin/bash
# Build script for MES Extractor executable (Linux/Mac)
# This script will create a standalone executable

echo "Building MES Extractor executable..."
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.6+ from your package manager"
    exit 1
fi

echo "Installing PyInstaller..."
pip3 install -r build_requirements.txt

if [ $? -ne 0 ]; then
    echo "Error: Failed to install PyInstaller"
    exit 1
fi

echo
echo "Building executable..."
pyinstaller --onefile --console --name mes_extractor mes_extractor.py

if [ $? -ne 0 ]; then
    echo "Error: Failed to build executable"
    exit 1
fi

echo
echo "Build completed successfully!"
echo "Executable created: dist/mes_extractor"
echo

# Test the executable
if [ -f "dist/mes_extractor" ]; then
    echo "Testing executable..."
    ./dist/mes_extractor --help
    echo
    echo "Build successful! You can find the executable in the 'dist' folder."
else
    echo "Warning: Executable not found in expected location"
fi

echo
