# CINE MONGOLIA one-click starter for Windows PowerShell
# Opens backend and frontend in separate PowerShell windows.

Set-Location -Path $PSScriptRoot
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$PSScriptRoot\START_BACKEND_WINDOWS.ps1`""
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$PSScriptRoot\START_FRONTEND_WINDOWS.ps1`""
