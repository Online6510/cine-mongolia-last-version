# CINE MONGOLIA Backend Starter for Windows PowerShell
# Run this file from the project root: cinev2-main

Set-Location -Path $PSScriptRoot
Set-Location -Path ".\backend"

if (!(Test-Path ".\.venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Cyan
    python -m venv .venv
}

Write-Host "Activating virtual environment..." -ForegroundColor Cyan
. .\.venv\Scripts\Activate.ps1

Write-Host "Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

Write-Host "Installing backend requirements..." -ForegroundColor Cyan
python -m pip install -r requirements.txt

if (!(Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
    Write-Host "Created backend .env from .env.example. Edit bank account/JWT settings before production." -ForegroundColor Yellow
}

Write-Host "Starting backend on http://localhost:8001" -ForegroundColor Green
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
