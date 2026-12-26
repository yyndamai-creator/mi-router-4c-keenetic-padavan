# Download the firmware images into the firmware/ folder (next to the program).
# The images are not kept in git; this pulls them from the public Mi-4C image repo
# and checks each one against its SHA-256.
#
#   powershell -ExecutionPolicy Bypass -File tools\fetch-firmware.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$fw = Join-Path $root "firmware"
New-Item -ItemType Directory -Force $fw | Out-Null

$dl = "https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder/releases/download"

# name ; tag ; sha256 (empty = skip check)
$items = @(
  @{ name = "Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin"; tag = "kn2212-5.02.C.2.0-1";
     sha  = "5d4274958beff8628e711e9f6af9b8ef2787abeb58567e0ecb4a08b9a2860631" },
  @{ name = "Full_Xiaomi_4C_official_EnBreed_dump.bin"; tag = "r4cm-breed-0x50000"; sha = "" }
)

foreach ($it in $items) {
  $out = Join-Path $fw $it.name
  if ((Test-Path $out) -and $it.sha -ne "" -and
      ((Get-FileHash $out -Algorithm SHA256).Hash.ToLower() -eq $it.sha)) {
    Write-Host "ok (cached): $($it.name)"; continue
  }
  $url = "$dl/$($it.tag)/$($it.name)"
  Write-Host "downloading: $($it.name)"
  Invoke-WebRequest -Uri $url -OutFile $out
  if ($it.sha -ne "") {
    $got = (Get-FileHash $out -Algorithm SHA256).Hash.ToLower()
    if ($got -ne $it.sha) { Remove-Item $out -Force; throw "checksum mismatch: $($it.name)" }
    Write-Host "verified: $($it.name)"
  }
}
Write-Host "done -> $fw"
