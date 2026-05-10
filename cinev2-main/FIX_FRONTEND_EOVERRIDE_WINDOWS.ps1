Write-Host "=== CINE MONGOLIA FRONTEND CLEAN FIX ===" -ForegroundColor Cyan
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Frontend = Join-Path $Root "frontend"

if (!(Test-Path $Frontend)) {
  Write-Host "ERROR: frontend folder олдсонгүй. Энэ script-ийг cinev2-main folder дотроос ажиллуулна." -ForegroundColor Red
  exit 1
}

Set-Location $Frontend
Write-Host "Current folder: $Frontend" -ForegroundColor Yellow

Write-Host "Cleaning old npm files..." -ForegroundColor Yellow
Remove-Item .\node_modules -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item .\package-lock.json -Force -ErrorAction SilentlyContinue

Write-Host "Installing dependencies..." -ForegroundColor Yellow
npm install --legacy-peer-deps
if ($LASTEXITCODE -ne 0) {
  Write-Host "npm install failed. Cleaning npm cache and retrying..." -ForegroundColor Yellow
  npm cache clean --force
  npm install --legacy-peer-deps
}

if ($LASTEXITCODE -ne 0) {
  Write-Host "ERROR: npm install амжилтгүй боллоо." -ForegroundColor Red
  exit 1
}

Write-Host "Starting frontend..." -ForegroundColor Green
npm start
