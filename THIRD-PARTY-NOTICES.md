# Third-party notices

Xiaomi Flash Studio bundles or downloads a few pieces of software that other
people wrote. Credit and licences below.

## Bundled in this repository (`assets/`)

- **Breed** web-recovery bootloader (`assets/breed/breed-recovery.bin`)
  by hackpascal. Freeware, redistributed as-is. <https://breed.hackpascal.net/>
- **OpenWRTInvasion** exploit payload (`assets/exploit/script.sh`,
  `speedtest_urls_template.xml`) — derived from the OpenWRTInvasion project,
  GPL-3.0. <https://github.com/acecilia/OpenWRTInvasion>
- **BusyBox** (`assets/exploit/busybox-mipsel`), GPL-2.0.
  <https://busybox.net/>
- **Dropbear SSH** (`assets/exploit/dropbearStaticMipsel.tar.bz2`), MIT-style
  licence. <https://matt.ucc.asn.au/dropbear/dropbear.html>

## Downloaded at build/first run (not stored in git)

Firmware images come from the public Mi Router 4C image repository and are only
fetched on demand (see `tools/fetch-firmware.ps1`):

- **xiv3r / Xiaomi-Router-4C-OpenWRT-Image-Builder** — the actual download host.
  <https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder>
- **KeeneticOS** is a product of Keenetic Limited; the 4C image is an unofficial,
  unsigned community rebuild. Not affiliated with or endorsed by Keenetic.
- **OpenWrt** (GPL-2.0) and **ImmortalWrt** (GPL) — upstream open-source firmware.
- **Stock MiWiFi** firmware is © Xiaomi, included only for restoring a router to
  its original state.

Xiaomi, Mi Router, Keenetic, OpenWrt and ImmortalWrt are trademarks of their
respective owners. This project is an independent tool and is not affiliated with
any of them.
