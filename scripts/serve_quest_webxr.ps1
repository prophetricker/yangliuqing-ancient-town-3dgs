$ErrorActionPreference = "Stop"

$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $root
Write-Host "Quest WebXR: http://127.0.0.1:4173/quest-webxr/"
Write-Host "Press Ctrl+C to stop the local server."
python -m http.server 4173 --bind 0.0.0.0
