$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
Write-Host "今天吃什么已启动：http://localhost:8000"
python -m http.server 8000

