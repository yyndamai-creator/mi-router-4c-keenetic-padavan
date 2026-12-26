# Build the distributable release: the EXE with the firmware already next to it,
# zipped so a user unzips once and everything is ready (nothing to download).
#
#   powershell -ExecutionPolicy Bypass -File make-release.ps1

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $here

# version from app.py
$ver = (Select-String -Path "app.py" -Pattern 'VERSION\s*=\s*"([^"]+)"').Matches[0].Groups[1].Value
Write-Host "version: $ver"

# 1) build the EXE
powershell -ExecutionPolicy Bypass -File build-exe.ps1
if (-not (Test-Path "dist\XiaomiFlashStudio.exe")) { throw "EXE build failed" }

# 2) make sure the firmware is downloaded
powershell -ExecutionPolicy Bypass -File tools\fetch-firmware.ps1

# 3) stage everything the user needs
$stage = "releases\XiaomiFlashStudio-$ver"
Remove-Item -Recurse -Force $stage -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force "$stage\firmware" | Out-Null
New-Item -ItemType Directory -Force "$stage\docs" | Out-Null
Copy-Item "dist\XiaomiFlashStudio.exe" $stage
Copy-Item "firmware\*" "$stage\firmware" -Recurse
Copy-Item "docs\*.pdf" "$stage\docs"
Copy-Item "README.md","README.ru.md","README.tr.md","LICENSE","THIRD-PARTY-NOTICES.md" $stage

# 4) zip it
$zip = "releases\XiaomiFlashStudio-$ver-win64.zip"
Remove-Item $zip -Force -ErrorAction SilentlyContinue
Compress-Archive -Path "$stage\*" -DestinationPath $zip
Write-Host ""
Write-Host "release: $zip"
Get-Item $zip | Select-Object Name, @{n="MB";e={[math]::Round($_.Length/1MB,1)}}
