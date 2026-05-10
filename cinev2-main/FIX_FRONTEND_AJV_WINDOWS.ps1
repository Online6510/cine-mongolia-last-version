# Fix CRA/CRACO AJV dependency error on Windows/Node 22
# Run from project root: cinev2-main

Set-Location -Path $PSScriptRoot
Set-Location -Path ".\frontend"

Write-Host "Cleaning old frontend install..." -ForegroundColor Yellow
if (Test-Path ".\node_modules") { Remove-Item ".\node_modules" -Recurse -Force }
if (Test-Path ".\package-lock.json") { Remove-Item ".\package-lock.json" -Force }

Write-Host "Installing stable AJV dependencies..." -ForegroundColor Cyan
npm install --legacy-peer-deps
npm install ajv@8.17.1 ajv-keywords@5.1.0 --save --legacy-peer-deps

Write-Host "Starting frontend..." -ForegroundColor Green
npm start
