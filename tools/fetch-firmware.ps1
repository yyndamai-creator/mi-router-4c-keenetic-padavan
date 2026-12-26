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

# Each image is mirrored on our own release first, then the upstream repo as a
# backup, so the download keeps working if an upstream release is moved or removed.
# name ; url list (our mirror first) ; sha256 (empty = skip the check)
$ours = "https://github.com/yyndamai-creator/mi-router-4c-keenetic-padavan/releases/download/firmware-assets"
$items = @(
  @{ name = "Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin";
     urls = @("$ours/Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin",
              "https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder/releases/download/kn2212-5.02.C.2.0-1/Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin");
     sha  = "5d4274958beff8628e711e9f6af9b8ef2787abeb58567e0ecb4a08b9a2860631" },
  @{ name = "MI-4C_3.4.3.9-099.trx";
     urls = @("$ours/MI-4C_3.4.3.9-099.trx",
              "https://github.com/irisvn/Xiaomi-Padavan/releases/download/v3.4.3.9/MI-4C_3.4.3.9-099.trx");
     sha  = "04b977b6e9a7f2a1ba54ded24270b26d40dfcbbd974a579764ed12063122d1e6" },
  @{ name = "MiWiFi_4C_2.14.506_Breed_0x50000.bin";
     urls = @("$ours/MiWiFi_4C_2.14.506_Breed_0x50000.bin",
              "https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder/releases/download/r4cm-breed-0x50000/MiWiFi_4C_2.14.506_Breed_0x50000.bin");
     sha  = "2167a35db884c28ef59aac47042bd300f74564acc7f690698f84d2fd0edc5ff0" },
  # --- Mi Router 3C (R3L) images ---
  @{ name = "openwrt-24.10.5-ramips-mt76x8-xiaomi_miwifi-3c-squashfs-sysupgrade.bin";
     urls = @("$ours/openwrt-24.10.5-ramips-mt76x8-xiaomi_miwifi-3c-squashfs-sysupgrade.bin",
              "https://downloads.openwrt.org/releases/24.10.5/targets/ramips/mt76x8/openwrt-24.10.5-ramips-mt76x8-xiaomi_miwifi-3c-squashfs-sysupgrade.bin");
     sha  = "3f302b4ad58c558b352eee9f6d936604f3c92de761e2e6d741fdc9be10cfcee4" },
  @{ name = "MI-3C_20220514_23387b2.trx";
     urls = @("$ours/MI-3C_20220514_23387b2.trx",
              "https://github.com/minax007/XIAOMI_MI-3C_Padavan/releases/download/23387b2/MI-3C_20220514_23387b2.trx");
     sha  = "f2d026780c0e1260afb9c5366045ffc65ad26e88bb9ec190b8929fe8b53bc7be" }
)

foreach ($it in $items) {
  $out = Join-Path $fw $it.name
  if ((Test-Path $out) -and $it.sha -ne "" -and
      ((Get-FileHash $out -Algorithm SHA256).Hash.ToLower() -eq $it.sha)) {
    Write-Host "ok (cached): $($it.name)"; continue
  }
  $ok = $false
  foreach ($url in $it.urls) {
    try {
      Write-Host "downloading: $($it.name)  <-  $url"
      Invoke-WebRequest -Uri $url -OutFile $out
      if ($it.sha -ne "") {
        $got = (Get-FileHash $out -Algorithm SHA256).Hash.ToLower()
        if ($got -ne $it.sha) { Remove-Item $out -Force; throw "checksum mismatch" }
      }
      Write-Host "verified: $($it.name)"; $ok = $true; break
    } catch {
      Write-Host "  failed ($($_.Exception.Message)), trying next source"
      if (Test-Path $out) { Remove-Item $out -Force -ErrorAction SilentlyContinue }
    }
  }
  if (-not $ok) { throw "could not download $($it.name) from any source" }
}
Write-Host "done -> $fw"
