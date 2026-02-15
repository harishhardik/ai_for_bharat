# Quick Start - AI Learning Assistant
# This script starts MongoDB and sets up the development environment

Write-Host "`n=== AI Learning Assistant - Quick Start ===`n" -ForegroundColor Cyan

# Step 1: Check if Docker Desktop is running
Write-Host "Step 1: Checking Docker..." -ForegroundColor Yellow
try {
    docker ps > $null 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Docker is running" -ForegroundColor Green
    } else {
        throw "Docker not responding"
    }
} catch {
    Write-Host "  ✗ Docker Desktop is not running!" -ForegroundColor Red
    Write-Host "`n  Please start Docker Desktop and try again.`n" -ForegroundColor Yellow
    exit 1
}

# Step 2: Start MongoDB
Write-Host "`nStep 2: Starting MongoDB..." -ForegroundColor Yellow
$mongoExists = docker ps -a --format "{{.Names}}" | Select-String -Pattern "^mongodb$"

if ($mongoExists) {
    Write-Host "  MongoDB container exists, starting it..." -ForegroundColor Gray
    docker start mongodb > $null 2>&1
    Write-Host "  ✓ MongoDB started" -ForegroundColor Green
} else {
    Write-Host "  Creating MongoDB container..." -ForegroundColor Gray
    docker run -d -p 27017:27017 --name mongodb mongo:7.0 > $null 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ MongoDB created and started" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Failed to start MongoDB" -ForegroundColor Red
        exit 1
    }
}

Start-Sleep -Seconds 2

# Step 3: Setup Backend
Write-Host "`nStep 3: Setting up Backend..." -ForegroundColor Yellow

if (-not (Test-Path "backend\venv")) {
    Write-Host "  Creating virtual environment..." -ForegroundColor Gray
    py -m venv backend\venv
}

Write-Host "  Installing dependencies..." -ForegroundColor Gray
& backend\venv\Scripts\python.exe -m pip install --quiet --upgrade pip
& backend\venv\Scripts\python.exe -m pip install --quiet -r backend\requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Backend ready" -ForegroundColor Green
} else {
    Write-Host "  ✗ Failed to install backend dependencies" -ForegroundColor Red
    Write-Host "  Try running: cd backend; .\venv\Scripts\Activate.ps1; pip install -r requirements.txt" -ForegroundColor Yellow
}

# Step 4: Setup Frontend
Write-Host "`nStep 4: Setting up Frontend..." -ForegroundColor Yellow

if (-not (Test-Path "frontend\node_modules")) {
    Write-Host "  Installing dependencies (this may take a few minutes)..." -ForegroundColor Gray
    Push-Location frontend
    npm install --silent
    Pop-Location
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Frontend ready" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Failed to install frontend dependencies" -ForegroundColor Red
        Write-Host "  Try running: cd frontend; npm install" -ForegroundColor Yellow
    }
} else {
    Write-Host "  ✓ Frontend dependencies already installed" -ForegroundColor Green
}

# Step 5: Start the servers
Write-Host "`n=== Starting Application ===`n" -ForegroundColor Cyan

Write-Host "Starting Backend Server..." -ForegroundColor Yellow
$backendJob = Start-Job -ScriptBlock {
    param($workDir)
    Set-Location $workDir
    & backend\venv\Scripts\python.exe backend\app.py
} -ArgumentList $PWD

Start-Sleep -Seconds 3

Write-Host "Starting Frontend Server..." -ForegroundColor Yellow
$frontendJob = Start-Job -ScriptBlock {
    param($workDir)
    Set-Location "$workDir\frontend"
    npm run dev
} -ArgumentList $PWD

Write-Host "`n=== Application Started! ===`n" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "Backend:  http://localhost:5000" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop the servers`n" -ForegroundColor Yellow

# Monitor the jobs
try {
    while ($true) {
        Start-Sleep -Seconds 1
        
        # Check if jobs are still running
        if ($backendJob.State -ne "Running") {
            Write-Host "`nBackend stopped unexpectedly!" -ForegroundColor Red
            Receive-Job $backendJob
            break
        }
        if ($frontendJob.State -ne "Running") {
            Write-Host "`nFrontend stopped unexpectedly!" -ForegroundColor Red
            Receive-Job $frontendJob
            break
        }
    }
} finally {
    Write-Host "`nStopping servers..." -ForegroundColor Yellow
    Stop-Job $backendJob, $frontendJob -ErrorAction SilentlyContinue
    Remove-Job $backendJob, $frontendJob -ErrorAction SilentlyContinue
    Write-Host "Servers stopped.`n" -ForegroundColor Green
}
