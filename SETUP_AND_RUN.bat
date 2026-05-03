@echo off
title Face Attendance System - Auto Setup
color 0A

echo ============================================
echo   Face Attendance System - Auto Setup
echo ============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo [ERROR] Python is NOT installed!
    echo.
    echo Please install Python 3.9 from:
    echo https://www.python.org/downloads/release/python-3913/
    echo.
    echo IMPORTANT: Check "Add Python to PATH" during install!
    echo.
    pause
    exit /b
)

echo [OK] Python found!
echo.

:: Move to the folder where this bat file is located
cd /d "%~dp0"

:: Create required folders if they don't exist
echo [1/4] Creating required folders...
if not exist "TrainingImage" mkdir TrainingImage
if not exist "TrainingImageLabel" mkdir TrainingImageLabel
if not exist "StudentDetails" mkdir StudentDetails
if not exist "Attendance" mkdir Attendance
echo [OK] Folders ready!
echo.

:: Install required packages
echo [2/4] Installing required Python packages...
echo This may take 2-5 minutes on first run. Please wait...
echo.
pip install numpy opencv-contrib-python opencv-python openpyxl pandas pillow pyttsx3 --quiet
if errorlevel 1 (
    color 0C
    echo [ERROR] Package installation failed!
    echo Try running this file as Administrator.
    pause
    exit /b
)
echo [OK] All packages installed!
echo.

:: Check attendance.py exists
echo [3/4] Checking project files...
if not exist "attendance.py" (
    color 0C
    echo [ERROR] attendance.py not found!
    echo Make sure SETUP_AND_RUN.bat is inside the project folder.
    pause
    exit /b
)
echo [OK] Project files found!
echo.

:: Run the project
echo [4/4] Launching Face Attendance System...
echo.
echo ============================================
echo   App is starting! A window will open now.
echo ============================================
echo.
python attendance.py

if errorlevel 1 (
    color 0C
    echo.
    echo [ERROR] Something went wrong while running the app.
    echo Check the error message above.
    echo.
    pause
)
