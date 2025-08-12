@echo off
REM Prepare files for GitHub release
REM This script copies the necessary files to a release folder

echo Preparing files for GitHub release...
echo.

REM Create release folder
if not exist "release" mkdir release

REM Copy executable and batch file
copy "dist\mes_extractor.exe" "release\"
copy "mes_extractor.bat" "release\"

REM Copy documentation
copy "README.md" "release\"
copy "RELEASE_NOTES.md" "release\"

REM Create a simple usage instruction file for the release
echo Creating usage instructions...
(
echo MES Text Extractor v1.0.0
echo.
echo QUICK START:
echo 1. Extract all files to a folder
echo 2. Drag and drop .mes files onto mes_extractor.bat
echo 3. Or run from command line: mes_extractor.exe your_file.mes
echo.
echo For detailed instructions, see README.md
echo.
echo Files included:
echo - mes_extractor.exe   ^(Main executable^)
echo - mes_extractor.bat   ^(Drag-and-drop helper^)
echo - README.md           ^(Full documentation^)
echo - RELEASE_NOTES.md    ^(Version history^)
echo - USAGE.txt           ^(This file^)
) > "release\USAGE.txt"

echo.
echo Release files prepared in 'release' folder:
dir release

echo.
echo Files ready for GitHub release!
echo Upload the contents of the 'release' folder to GitHub releases.
pause
