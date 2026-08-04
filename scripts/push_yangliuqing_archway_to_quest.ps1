$ErrorActionPreference = "Stop"
$adb = "D:\MyProject\tools\android-platform-tools\current\platform-tools\adb.exe"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$video = Join-Path $root "media\preview\yangliuqing_archway_60s_360.mp4"
$before = Join-Path $root "media\preview\yangliuqing_archway_before.png"
$after = Join-Path $root "media\preview\yangliuqing_archway_after.png"

if (-not (Test-Path -LiteralPath $adb)) { throw "adb not found at $adb" }
foreach ($file in @($video, $before, $after)) {
    if (-not (Test-Path -LiteralPath $file)) { throw "file not found: $file" }
}

$state = (& $adb get-state 2>$null).Trim()
if ($state -ne "device") {
    throw "Quest is not authorized. Confirm USB debugging in the headset, then rerun this script. Current state: $state"
}

& $adb shell mkdir -p /sdcard/Movies/YangliuqingVR /sdcard/Pictures/YangliuqingVR
& $adb push $video /sdcard/Movies/YangliuqingVR/yangliuqing_archway_60s_360.mp4
& $adb push $before /sdcard/Pictures/YangliuqingVR/yangliuqing_archway_before.png
& $adb push $after /sdcard/Pictures/YangliuqingVR/yangliuqing_archway_after.png
& $adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Movies/YangliuqingVR/yangliuqing_archway_60s_360.mp4
& $adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/YangliuqingVR/yangliuqing_archway_before.png
& $adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/YangliuqingVR/yangliuqing_archway_after.png
Write-Host "Yangliuqing archway preview pushed. Reopen Files on Quest to refresh Movies/Pictures."
