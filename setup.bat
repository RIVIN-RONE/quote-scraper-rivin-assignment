@echo off
echo ========================================
echo Quote Scraper Setup for Windows
echo ========================================
echo.

echo [1/6] Checking Python...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found! Install from python.org
    pause
    exit /b 1
)
echo.

echo [2/6] Creating virtual environment...
python -m venv venv
echo.

echo [3/6] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo [4/6] Upgrading pip...
python -m pip install --upgrade pip
echo.

echo [5/6] Installing dependencies...
pip install -r requirements.txt
echo.

echo [6/6] Installing Playwright browsers...
echo This may take a few minutes...
playwright install chromium
echo.

echo Checking .env file...
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo .env file created!
) else (
    echo .env file already exists.
)
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To run the application:
echo   1. Activate virtual environment: venv\Scripts\activate
echo   2. Run: python main.py
echo   3. Visit: http://localhost:8000/docs
echo.
pause
