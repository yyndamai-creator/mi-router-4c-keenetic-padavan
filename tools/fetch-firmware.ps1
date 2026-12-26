# Download the firmware images into the firmware/ folder (next to the program).
# The images are not kept in git; this pulls them from the public image repos
# and checks each one against its SHA-256.
#
#   powershell -ExecutionPolicy Bypass -File tools\fetch-firmware.ps1
#
# Keep this list in step with engine/firmware.py (CATALOG).

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$fw = Join-Path $root "firmware"
New-Item -ItemType Directory -Force $fw | Out-Null

# name ; full url ; sha256 (empty = skip the check)
$items = @(
  @{ name = "Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin";
     url  = "https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder/releases/download/kn2212-5.02.C.2.0-1/Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin";
     sha  = "5d4274958beff8628e711e9f6af9b8ef2787abeb58567e0ecb4a08b9a2860631" },
  @{ name = "MI-4C_3.4.3.9-099.trx";
     url  = "https://github.com/irisvn/Xiaomi-Padavan/releases/download/v3.4.3.9/MI-4C_3.4.3.9-099.trx";
     sha  = "04b977b6e9a7f2a1ba54ded24270b26d40dfcbbd974a579764ed12063122d1e6" },
  @{ name = "MiWiFi_4C_2.14.506_Breed_0x50000.bin";
     url  = "https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder/releases/download/r4cm-breed-0x50000/MiWiFi_4C_2.14.506_Breed_0x50000.bin";
     sha  = "2167a35db884c28ef59aac47042bd300f74564acc7f690698f84d2fd0edc5ff0" }
)

foreach ($it in $items) {
  $out = Join-Path $fw $it.name
  if ((Test-Path $out) -and $it.sha -ne "" -and
      ((Get-FileHash $out -Algorithm SHA256).Hash.ToLower() -eq $it.sha)) {
    Write-Host "ok (cached): $($it.name)"; continue
  }
  Write-Host "downloading: $($it.name)"
  Invoke-WebRequest -Uri $it.url -OutFile $out
  if ($it.sha -ne "") {
    $got = (Get-FileHash $out -Algorithm SHA256).Hash.ToLower()
    if ($got -ne $it.sha) { Remove-Item $out -Force; throw "checksum mismatch: $($it.name)" }
    Write-Host "verified: $($it.name)"
  }
}
Write-Host "done -> $fw"
