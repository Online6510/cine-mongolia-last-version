# CINE MONGOLIA Frontend Starter for Windows PowerShell
# Run this file from the project root: cinev2-main

Set-Location -Path $PSScriptRoot
Set-Location -Path ".\frontend"

if (!(Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
    Write-Host "Created frontend .env from .env.example." -ForegroundColor Yellow
}

Write-Host "Installing frontend packages..." -ForegroundColor Cyan
npm install --legacy-peer-deps
npm install ajv@8.17.1 ajv-keywords@5.1.0 --save --legacy-peer-deps

Write-Host "Starting frontend on http://localhost:3000" -ForegroundColor Green
npm start
