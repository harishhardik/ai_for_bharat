# Push to GitHub Script

Write-Host ""
Write-Host "=== Pushing AI Learning Assistant to GitHub ===" -ForegroundColor Cyan
Write-Host ""

# Check if git is installed
Write-Host "Checking Git installation..." -ForegroundColor Yellow
git --version
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Git is not installed!" -ForegroundColor Red
    Write-Host "Please install Git from: https://git-scm.com/download/win" -ForegroundColor Yellow
    pause
    exit 1
}
Write-Host "✓ Git is installed" -ForegroundColor Green
Write-Host ""

# Initialize git if not already initialized
if (-not (Test-Path ".git")) {
    Write-Host "Initializing Git repository..." -ForegroundColor Yellow
    git init
    Write-Host "✓ Git repository initialized" -ForegroundColor Green
} else {
    Write-Host "✓ Git repository already initialized" -ForegroundColor Green
}
Write-Host ""

# Add remote if not exists
Write-Host "Setting up remote repository..." -ForegroundColor Yellow
$remoteUrl = "https://github.com/harishhardik/ai_for_bharat.git"
$existingRemote = git remote get-url origin 2>$null

if ($existingRemote) {
    Write-Host "Remote already exists: $existingRemote" -ForegroundColor Gray
    if ($existingRemote -ne $remoteUrl) {
        Write-Host "Updating remote URL..." -ForegroundColor Yellow
        git remote set-url origin $remoteUrl
    }
} else {
    Write-Host "Adding remote..." -ForegroundColor Yellow
    git remote add origin $remoteUrl
}
Write-Host "✓ Remote configured: $remoteUrl" -ForegroundColor Green
Write-Host ""

# Add all files
Write-Host "Adding files to Git..." -ForegroundColor Yellow
git add .
Write-Host "✓ Files added" -ForegroundColor Green
Write-Host ""

# Commit
Write-Host "Creating commit..." -ForegroundColor Yellow
git commit -m "AI Learning Assistant - Complete Implementation with React frontend, Flask backend, MongoDB, JWT auth, and Docker deployment"
if ($LASTEXITCODE -ne 0) {
    Write-Host "Note: No changes to commit or commit failed" -ForegroundColor Yellow
}
Write-Host "✓ Commit created" -ForegroundColor Green
Write-Host ""

# Push to GitHub
Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "Repository: $remoteUrl" -ForegroundColor Cyan
Write-Host ""
Write-Host "You may be prompted for GitHub credentials..." -ForegroundColor Gray
Write-Host ""

git push -u origin main
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Push failed. Trying 'master' branch..." -ForegroundColor Yellow
    git branch -M main
    git push -u origin main
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "ERROR: Push failed!" -ForegroundColor Red
        Write-Host ""
        Write-Host "Common solutions:" -ForegroundColor Yellow
        Write-Host "1. Make sure you have access to the repository" -ForegroundColor White
        Write-Host "2. Check your GitHub credentials" -ForegroundColor White
        Write-Host "3. If repository doesn't exist, create it on GitHub first" -ForegroundColor White
        Write-Host "4. Try: git push -u origin main --force (if you're sure)" -ForegroundColor White
        Write-Host ""
        pause
        exit 1
    }
}

Write-Host ""
Write-Host "=== SUCCESS! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Your code has been pushed to:" -ForegroundColor Cyan
Write-Host "https://github.com/harishhardik/ai_for_bharat" -ForegroundColor White
Write-Host ""
Write-Host "View your repository:" -ForegroundColor Yellow
Write-Host "https://github.com/harishhardik/ai_for_bharat" -ForegroundColor Cyan
Write-Host ""

$openBrowser = Read-Host "Open repository in browser? (y/n)"
if ($openBrowser -eq "y") {
    Start-Process "https://github.com/harishhardik/ai_for_bharat"
}

Write-Host ""
Write-Host "Done!" -ForegroundColor Green
Write-Host ""
