# AI Learning Assistant - Start Script
Write-Host ""
Write-Host "=== AI Learning Assistant ===" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check Docker
Write-Host "Step 1: Checking Docker..." -ForegroundColor Yellow
docker ps *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Docker Desktop is not running!" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and try again." -ForegroundColor Yellow
    Write-Host ""
    pause
    exit 1
}
Write-Host "SUCCESS: Docker is running" -ForegroundColor Green
Write-Host ""

# Step 2: Start MongoDB
Write-Host "Step 2: Starting MongoDB..." -ForegroundColor Yellow
docker start mongodb *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Creating new MongoDB container..." -ForegroundColor Gray
    docker run -d -p 27017:27017 --name mongodb mongo:7.0 *> $null
}
Write-Host "SUCCESS: MongoDB is running" -ForegroundColor Green
Write-Host ""

# Step 3: Setup Backend
Write-Host "Step 3: Setting up Backend..." -ForegroundColor Yellow
if (!(Test-Path "backend\venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Gray
    py -m venv backend\venv
}
Write-Host "Installing dependencies..." -ForegroundColor Gray
& backend\venv\Scripts\python.exe -m pip install -q --upgrade pip
& backend\venv\Scripts\python.exe -m pip install -q -r backend\requirements.txt
Write-Host "SUCCESS: Backend ready" -ForegroundColor Green
Write-Host ""

# Step 4: Setup Frontend
Write-Host "Step 4: Setting up Frontend..." -ForegroundColor Yellow
if (!(Test-Path "frontend\node_modules")) {
    Write-Host "Installing dependencies (may take 2-3 minutes)..." -ForegroundColor Gray
    Set-Location frontend
    npm install
    Set-Location ..
}
Write-Host "SUCCESS: Frontend ready" -ForegroundColor Green
Write-Host ""

# Step 5: Start Servers
Write-Host "=== Starting Servers ===" -ForegroundColor Cyan
Write-Host ""

Write-Host "Opening Backend window..." -ForegroundColor Yellow
$backend = "cd '$PWD'; `$env:PYTHONPATH='$PWD'; backend\venv\Scripts\Activate.ps1; Write-Host 'Backend: http://localhost:5000' -ForegroundColor Green; py -m backend.app"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backend

Start-Sleep -Seconds 2

Write-Host "Opening Frontend window..." -ForegroundColor Yellow
$frontend = "cd '$PWD\frontend'; Write-Host 'Frontend: http://localhost:3000' -ForegroundColor Green; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontend

Write-Host ""
Write-Host "=== SUCCESS ===" -ForegroundColor Green
Write-Host ""
Write-Host "Two windows opened:" -ForegroundColor Cyan
Write-Host "  Backend:  http://localhost:5000" -ForegroundColor White
Write-Host "  Frontend: http://localhost:3000" -ForegroundColor White
Write-Host ""
Write-Host "Wait 10 seconds, then press Enter to open browser..." -ForegroundColor Yellow
pause
Start-Process "http://localhost:3000"
