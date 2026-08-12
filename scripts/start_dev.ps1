# Start HITMS development environment (Windows)
# Run from repository root: .\scripts\start_dev.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"

Write-Host "=== HITMS Development Startup ===" -ForegroundColor Cyan

# Backend setup
Set-Location $backend
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..."
    python -m venv venv
    .\venv\Scripts\pip install -r requirements.txt
}

$env:USE_SQLITE = "true"
$env:USE_INMEMORY_CHANNELS = "true"
$env:DJANGO_SETTINGS_MODULE = "hitms.settings.development"

Write-Host "Running migrations..."
.\venv\Scripts\python manage.py migrate --noinput
Write-Host "Seeding data (if needed)..."
.\venv\Scripts\python manage.py seed_data 2>$null

Write-Host ""
Write-Host "Starting backend on http://127.0.0.1:8001" -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
    Set-Location '$backend'
    `$env:USE_SQLITE='true'
    `$env:USE_INMEMORY_CHANNELS='true'
    `$env:DJANGO_SETTINGS_MODULE='hitms.settings.development'
    .\venv\Scripts\python manage.py runserver 127.0.0.1:8001
"@

Start-Sleep -Seconds 3

# Frontend setup
Set-Location $frontend
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing frontend dependencies..."
    npm install
}

Write-Host "Starting frontend on http://localhost:5173" -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
    Set-Location '$frontend'
    `$env:VITE_API_BASE_URL='http://127.0.0.1:8001/api/v1'
    npm run dev
"@

Write-Host ""
Write-Host "HITMS is starting in separate windows." -ForegroundColor Cyan
Write-Host "  Web UI:  http://localhost:5173"
Write-Host "  API:     http://127.0.0.1:8001/api/v1/"
Write-Host "  Login:   itadmin / ChangeMe123!"
Write-Host ""
Write-Host "See docs/HOW_TO_RUN.md for full instructions."
