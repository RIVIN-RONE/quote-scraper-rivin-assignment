# Quote Scraper Setup Script for Windows
# Run this in PowerShell

Write-Host "Starting Quote Scraper Project Setup..." -ForegroundColor Green
Write-Host ""

# -----------------------------
# Check Python installation
# -----------------------------
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "Python not found! Please install Python 3.8+ from python.org" -ForegroundColor Red
    exit 1
}

# -----------------------------
# Create virtual environment
# -----------------------------
Write-Host ""
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
if (-Not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "Virtual environment already exists" -ForegroundColor Cyan
}

# -----------------------------
# Activate virtual environment
# -----------------------------
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# -----------------------------
# Upgrade pip
# -----------------------------
Write-Host ""
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# -----------------------------
# Install dependencies
# -----------------------------
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# -----------------------------
# Install Playwright browsers
# -----------------------------
Write-Host ""
Write-Host "Installing Playwright browser (Chromium)..." -ForegroundColor Yellow
python -m playwright install chromium

# -----------------------------
# Create .env file if missing
# -----------------------------
if (-Not (Test-Path ".env")) {
    Write-Host ""
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host ".env file created (default admin/admin)" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host ".env file already exists" -ForegroundColor Green
}

# -----------------------------
# Final message
# -----------------------------
Write-Host ""
Write-Host "Setup completed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Activate venv (if not active):" -ForegroundColor White
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host "2. Run the app:" -ForegroundColor White
Write-Host "   python main.py" -ForegroundColor Yellow
Write-Host ""
Write-Host "Open API docs at: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
