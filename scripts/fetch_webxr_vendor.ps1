$ErrorActionPreference = "Stop"

$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$vendor = Join-Path $root "quest-webxr\vendor"
$utils = Join-Path $root "quest-webxr\utils"
New-Item -ItemType Directory -Force -Path $vendor | Out-Null
New-Item -ItemType Directory -Force -Path $utils | Out-Null

$base = "https://unpkg.com/three@0.180.0"
$files = @(
    @{ Url = "$base/build/three.module.js"; Name = "three.module.js" },
    @{ Url = "$base/build/three.core.js"; Name = "three.core.js" },
    @{ Url = "$base/examples/jsm/loaders/GLTFLoader.js"; Name = "GLTFLoader.js" },
    @{ Url = "$base/examples/jsm/webxr/VRButton.js"; Name = "VRButton.js" },
    @{ Url = "$base/examples/jsm/utils/BufferGeometryUtils.js"; Name = "..\utils\BufferGeometryUtils.js" }
)

foreach ($file in $files) {
    $destination = if ($file.Name.StartsWith("..\")) {
        Join-Path $utils "BufferGeometryUtils.js"
    } else {
        Join-Path $vendor $file.Name
    }
    Invoke-WebRequest -Uri $file.Url -OutFile $destination
    if ((Get-Item -LiteralPath $destination).Length -lt 1000) {
        throw "Downloaded vendor file is unexpectedly small: $destination"
    }
    Write-Host "Downloaded $($file.Name)"
}
