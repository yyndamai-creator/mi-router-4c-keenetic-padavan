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

# 4) write SHA256SUMS.txt inside the package so the user can verify every file
#    (Windows SmartScreen flags unsigned EXEs; a published checksum lets anyone
#    confirm the EXE is byte-for-byte the one we built before they run it).
$sumsFile = "$stage\SHA256SUMS.txt"
$lines = @()
Get-ChildItem -Path $stage -Recurse -File |
    Where-Object { $_.Name -ne "SHA256SUMS.txt" } |
    Sort-Object FullName |
    ForEach-Object {
        $rel = $_.FullName.Substring((Resolve-Path $stage).Path.Length + 1).Replace('\','/')
        $h = (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower()
        $lines += "$h  $rel"
    }
Set-Content -Path $sumsFile -Value $lines -Encoding ascii
Write-Host "checksums: $sumsFile ($($lines.Count) files)"

# 5) zip it
$zip = "releases\XiaomiFlashStudio-$ver-win64.zip"
Remove-Item $zip -Force -ErrorAction SilentlyContinue
Compress-Archive -Path "$stage\*" -DestinationPath $zip

# 6) checksum of the zip itself, next to it (for the GitHub release page)
$zipHash = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
"$zipHash  XiaomiFlashStudio-$ver-win64.zip" |
    Set-Content -Path "$zip.sha256" -Encoding ascii

Write-Host ""
Write-Host "release: $zip"
Write-Host "sha256:  $zipHash"
Get-Item $zip | Select-Object Name, @{n="MB";e={[math]::Round($_.Length/1MB,1)}}
