# AI Learning Assistant - Run Development Servers

Write-Host "=== AI Learning Assistant - Starting Development Servers ===" -ForegroundColor Cyan
Write-Host ""

# Check if MongoDB is running
Write-Host "Checking MongoDB connection..." -ForegroundColor Yellow
$mongoRunning = $false
try {
    $mongoTest = Test-NetConnection -ComputerName localhost -Port 27017 -WarningAction SilentlyContinue -ErrorAction SilentlyContinue
    if ($mongoTest.TcpTestSucceeded) {
        Write-Host "✓ MongoDB is running on port 27017" -ForegroundColor Green
        $mongoRunning = $true
    }
} catch {
    # Ignore error
}

if (-not $mongoRunning) {
    Write-Host "✗ MongoDB is not running!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please start MongoDB first:" -ForegroundColor Yellow
    Write-Host "  Option 1 - Docker: docker run -d -p 27017:27017 --name mongodb mongo:7.0" -ForegroundColor White
    Write-Host "  Option 2 - Local: Start MongoDB service" -ForegroundColor White
    Write-Host ""
    $continue = Read-Host "Continue anyway? (y/n)"
    if ($continue -ne "y") {
        exit 1
    }
}

Write-Host ""
Write-Host "Starting Backend Server..." -ForegroundColor Cyan

# Start backend in new window
$backendScript = @"
Set-Location '$PWD\backend'
& ..\backend\venv\Scripts\Activate.ps1
Write-Host '=== Backend Server ===' -ForegroundColor Cyan
Write-Host 'Starting Flask server on http://localhost:5000' -ForegroundColor Green
Write-Host 'Press Ctrl+C to stop' -ForegroundColor Yellow
Write-Host ''
py app.py
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

Write-Host "✓ Backend server starting in new window..." -ForegroundColor Green
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "Starting Frontend Server..." -ForegroundColor Cyan

# Start frontend in new window
$frontendScript = @"
Set-Location '$PWD\frontend'
Write-Host '=== Frontend Server ===' -ForegroundColor Cyan
Write-Host 'Starting Vite dev server on http://localhost:5173' -ForegroundColor Green
Write-Host 'Press Ctrl+C to stop' -ForegroundColor Yellow
Write-Host ''
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

Write-Host "✓ Frontend server starting in new window..." -ForegroundColor Green

Write-Host ""
Write-Host "=== Servers Started! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Access the application:" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:5173" -ForegroundColor White
Write-Host "  Backend:  http://localhost:5000" -ForegroundColor White
Write-Host "  Health:   http://localhost:5000/health" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to open the application in your browser..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "To stop the servers, close the PowerShell windows or press Ctrl+C in each." -ForegroundColor Yellow
