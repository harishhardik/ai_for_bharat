# AI Learning Assistant - Development Startup Script

Write-Host "=== AI Learning Assistant - Development Setup ===" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = py --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

# Setup Backend
Write-Host ""
Write-Host "=== Setting up Backend ===" -ForegroundColor Cyan

if (-not (Test-Path "backend\venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    py -m venv backend\venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
}

Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& backend\venv\Scripts\Activate.ps1

Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
py -m pip install --upgrade pip
py -m pip install -r backend\requirements.txt

Write-Host "✓ Backend setup complete" -ForegroundColor Green

# Setup Frontend
Write-Host ""
Write-Host "=== Setting up Frontend ===" -ForegroundColor Cyan

if (-not (Test-Path "frontend\node_modules")) {
    Write-Host "Installing Node.js dependencies..." -ForegroundColor Yellow
    Set-Location frontend
    npm install
    Set-Location ..
    Write-Host "✓ Frontend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✓ Frontend dependencies already installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "=== Setup Complete! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Note: MongoDB is required but not detected." -ForegroundColor Yellow
Write-Host "Options:" -ForegroundColor Yellow
Write-Host "  1. Install MongoDB locally: https://www.mongodb.com/try/download/community" -ForegroundColor White
Write-Host "  2. Use Docker: docker run -d -p 27017:27017 --name mongodb mongo:7.0" -ForegroundColor White
Write-Host "  3. Use MongoDB Atlas (cloud): https://www.mongodb.com/cloud/atlas" -ForegroundColor White
Write-Host ""
Write-Host "To start the application:" -ForegroundColor Cyan
Write-Host "  1. Start MongoDB (see options above)" -ForegroundColor White
Write-Host "  2. Run: .\run-dev.ps1" -ForegroundColor White
Write-Host ""
