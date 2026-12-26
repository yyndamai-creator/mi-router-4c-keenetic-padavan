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

# clean old build
Remove-Item -Recurse -Force build, dist, "XiaomiFlashStudio.spec" -ErrorAction SilentlyContinue

# one-file, windowed (GUI), bundle assets + docs
& $py -m PyInstaller --noconfirm --onefile --windowed `
  --name "XiaomiFlashStudio" `
  --add-data "assets;assets" `
  --add-data "docs;docs" `
  --collect-submodules requests `
  app.py

if (Test-Path "dist\XiaomiFlashStudio.exe") {
  Write-Host ""
  Write-Host "BUILT: dist\XiaomiFlashStudio.exe"
  Get-Item "dist\XiaomiFlashStudio.exe" | Select-Object Name, @{n="MB";e={[math]::Round($_.Length/1MB,1)}}
} else {
  throw "Build failed - see PyInstaller output above."
}
