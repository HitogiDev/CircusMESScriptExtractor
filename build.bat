@echo off
REM Build script for MES Extractor executable
REM This script will create a standalone .exe file

echo Building MES Extractor executable...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.6+ from https://python.org
    pause
    exit /b 1
)

echo Installing PyInstaller...
pip install -r build_requirements.txt

if %errorlevel% neq 0 (
    echo Error: Failed to install PyInstaller
    pause
    exit /b 1
)

echo.
echo Building executable...
pyinstaller --onefile --console --name mes_extractor mes_extractor.py

if %errorlevel% neq 0 (
    echo Error: Failed to build executable
    pause
    exit /b 1
)

echo.
echo Build completed successfully!
echo Executable created: dist\mes_extractor.exe
echo.

REM Test the executable
if exist "dist\mes_extractor.exe" (
    echo Testing executable...
    dist\mes_extractor.exe --help
    echo.
    echo Build successful! You can find the executable in the 'dist' folder.
) else (
    echo Warning: Executable not found in expected location
)

echo.
pause
