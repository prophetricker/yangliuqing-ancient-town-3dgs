$ErrorActionPreference = "Stop"
$adb = "D:\MyProject\tools\android-platform-tools\current\platform-tools\adb.exe"
$video = Join-Path $PSScriptRoot "..\media\preview\yangliuqing_shijia_gate_60s_360.mp4"
$video = (Resolve-Path -LiteralPath $video).Path
$remote = "/sdcard/Movies/YangliuqingVR/yangliuqing_shijia_gate_360.mp4"

if (-not (Test-Path -LiteralPath $adb)) { throw "adb not found at $adb" }
if (-not (Test-Path -LiteralPath $video)) { throw "preview video not found at $video" }

& $adb wait-for-device
& $adb shell mkdir -p /sdcard/Movies/YangliuqingVR
& $adb push $video $remote
& $adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d "file://$remote"
& $adb shell ls -l $remote
Write-Host "Media scan requested. Close and reopen the Quest Files app to refresh Movies."
