# Fix Backend Dependencies
Write-Host ""
Write-Host "=== Fixing Backend Dependencies ===" -ForegroundColor Cyan
Write-Host ""

Write-Host "Installing/updating backend dependencies..." -ForegroundColor Yellow
& backend\venv\Scripts\python.exe -m pip install --upgrade pip
& backend\venv\Scripts\python.exe -m pip install -r backend\requirements.txt

Write-Host ""
Write-Host "=== Done ===" -ForegroundColor Green
Write-Host ""
Write-Host "Now close the backend window and run .\start.ps1 again" -ForegroundColor Yellow
Write-Host ""
pause
