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

Write-Host "Model:"
& $adb shell getprop ro.product.model
Write-Host "Android:"
& $adb shell getprop ro.build.version.release
Write-Host "Device serial:"
& $adb get-serialno
