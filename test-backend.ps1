# Test Backend Script
Write-Host "Testing Backend Setup..." -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& backend\venv\Scripts\Activate.ps1

# Test imports
Write-Host "Testing Python imports..." -ForegroundColor Yellow
py -c "import flask; print('Flask:', flask.__version__)"
py -c "import pymongo; print('PyMongo:', pymongo.__version__)"

Write-Host ""
Write-Host "Checking MongoDB connection..." -ForegroundColor Yellow
docker ps | findstr mongodb

Write-Host ""
Write-Host "Testing backend startup..." -ForegroundColor Yellow
Write-Host "Starting backend (press Ctrl+C to stop)..." -ForegroundColor Gray
Write-Host ""

Set-Location backend
py app.py
