@echo off
REM MES Text Extractor - Standalone Executable
REM Drag and drop .mes files or folders onto this script to extract text

if "%~1"=="" (
    echo MES Text Extractor v1.0
    echo.
    echo Usage: Drag and drop a .mes file or folder containing .mes files onto this script
    echo Or run: mes_extractor.bat "path\to\file.mes"
    echo.
    echo The standalone executable will extract text from MES files to TXT files.
    echo.
    pause
    exit /b
)

echo Processing: %~1
echo.
"%~dp0dist\mes_extractor.exe" "%~1"

echo.
echo Press any key to close...
pause >nul
