$ErrorActionPreference = "Stop"

$adb = "D:\MyProject\tools\android-platform-tools\current\platform-tools\adb.exe"
if (-not (Test-Path -LiteralPath $adb)) {
    throw "adb not found at $adb"
}

& $adb start-server | Out-Host
$devices = & $adb devices
$devices | Out-Host
$online = $devices | Where-Object { $_ -match "\tdevice$" }
if (-not $online) {
    Write-Host "No authorized Quest device found. Put on the headset and accept USB debugging."
    exit 2
}

& $adb reverse tcp:4173 tcp:4173
if ($LASTEXITCODE -ne 0) {
    throw "adb reverse failed with exit code $LASTEXITCODE"
}

& $adb shell am start -a android.intent.action.VIEW -d "http://localhost:4173/quest-webxr/"
if ($LASTEXITCODE -ne 0) {
    throw "Could not open Quest Browser"
}

Write-Host "Opened http://localhost:4173/quest-webxr/ on Quest."
