# Build Xiaomi Flash Studio into a single Windows EXE with PyInstaller.
# Run from this folder:  powershell -ExecutionPolicy Bypass -File build-exe.ps1
#
# No secret and no firmware image is bundled - only the public Breed + exploit
# tools under assets\ travel with the EXE.

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $here

# pick a Python that has tkinter + requests
$py = "python"
try { & $py -c "import tkinter, requests" 2>$null } catch {
  $cand = "C:\Program Files\Python312\python.exe"
  if (Test-Path $cand) { $py = $cand } else { throw "Python with tkinter+requests not found." }
}
Write-Host "Using Python: $py"

# ensure PyInstaller
& $py -c "import PyInstaller" 2>$null
if ($LASTEXITCODE -ne 0) {
  Write-Host "Installing PyInstaller..."
  & $py -m pip install --user pyinstaller
}

# refuse to build while an instance is running - it locks dist\ so PyInstaller
# can't overwrite the EXE and we'd silently ship the OLD build (hit 2026-12-26).
$running = Get-Process XiaomiFlashStudio -ErrorAction SilentlyContinue
if ($running) {
  throw "XiaomiFlashStudio.exe is running (PID $($running.Id -join ', ')). Close it and rebuild - otherwise the EXE can't be replaced and the old version would ship."
}

# clean old build
Remove-Item -Recurse -Force build, dist, "XiaomiFlashStudio.spec" -ErrorAction SilentlyContinue

# one-file, windowed (GUI), bundle assets + docs
$started = Get-Date
# --uac-admin bakes an elevation manifest into the EXE, so Windows asks for
# admin rights at launch (the tool changes network adapters/routes) - no in-app
# "run as admin?" question needed.
& $py -m PyInstaller --noconfirm --onefile --windowed --uac-admin `
  --name "XiaomiFlashStudio" `
  --add-data "assets;assets" `
  --add-data "docs;docs" `
  --collect-submodules requests `
  app.py

# PyInstaller must have exited 0 AND actually produced a fresh EXE, or we stop:
# an existence-only check once shipped a stale (locked) EXE.
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed (exit $LASTEXITCODE) - see output above." }
if (-not (Test-Path "dist\XiaomiFlashStudio.exe")) { throw "Build failed - no EXE produced." }
$exe = Get-Item "dist\XiaomiFlashStudio.exe"
if ($exe.LastWriteTime -lt $started) {
  throw "The EXE was not rebuilt (still the old file). Close any running copy and retry."
}
Write-Host ""
Write-Host "BUILT: dist\XiaomiFlashStudio.exe"
$exe | Select-Object Name, @{n="MB";e={[math]::Round($_.Length/1MB,1)}}
