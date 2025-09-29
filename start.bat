@echo off
title MIT App Inventor AIA Generator
echo =========================================
echo    MIT App Inventor AIA Generator
echo =========================================
echo.
echo Starting the web server...
echo Access the app at: http://127.0.0.1:5000
echo.
echo To stop the server, press Ctrl+C
echo.

REM Check if Python is available
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Start the Flask application
python app.py

echo.
echo Server stopped. Press any key to exit...
pause