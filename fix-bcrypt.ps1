# Fix bcrypt compatibility issue
Write-Host ""
Write-Host "=== Fixing bcrypt compatibility ===" -ForegroundColor Cyan
Write-Host ""

Write-Host "Uninstalling old packages..." -ForegroundColor Yellow
& backend\venv\Scripts\python.exe -m pip uninstall -y passlib bcrypt

Write-Host ""
Write-Host "Installing compatible bcrypt..." -ForegroundColor Yellow
& backend\venv\Scripts\python.exe -m pip install bcrypt==4.0.1

Write-Host ""
Write-Host "=== Done! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Now close the backend window and run .\start.ps1 again" -ForegroundColor Yellow
Write-Host ""
pause
