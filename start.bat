@echo off
title MIT App Inventor AIA Generator
echo =========================================
echo    MIT App Inventor AIA Generator
echo =========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Checking and installing required packages...
echo.

REM Install basic required packages
echo Installing Flask...
python -m pip install flask >nul 2>&1

echo Installing requests (for Hugging Face API)...
python -m pip install requests >nul 2>&1

REM Try to install Google GenAI (optional)
echo Installing Google GenAI (optional - for Gemini API)...
python -m pip install google-generativeai >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Warning: Could not install google-generativeai. Gemini API will not be available.
    echo You can still use Hugging Face API.
)

echo.
echo Starting the web server...
echo Access the app at: http://127.0.0.1:5000
echo.
echo Available APIs will be shown in the web interface.
echo To stop the server, press Ctrl+C
echo.

REM Start the Flask application
python app.py

echo.
echo Server stopped. Press any key to exit...
pause