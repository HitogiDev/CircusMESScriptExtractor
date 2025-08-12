@echo off
REM MES Text Extractor - Windows Batch Script
REM Drag and drop .mes files or folders onto this script to extract text

if "%~1"=="" (
    echo MES Text Extractor
    echo.
    echo Usage: Drag and drop a .mes file or folder containing .mes files onto this script
    echo Or run: extract_mes.bat "path\to\file.mes"
    echo.
    pause
    exit /b
)

echo Processing: %~1
python "%~dp0mes_extractor.py" "%~1"

echo.
echo Press any key to close...
pause >nul
