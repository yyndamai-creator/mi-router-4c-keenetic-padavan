# Xiaomi Flash Studio

A small Windows app that flashes cheap Xiaomi MT7628 routers off their Chinese
stock firmware — and back to stock when you want. Plug the router in, pick what
you want, press START. No soldering, no serial cable.

- **Mi Router 4C** (R4CM / KN-1310) and its 4A / R4AC siblings → **KeeneticOS
  5.2.2**, **OpenWrt / ImmortalWrt** or **Padavan**.
- **Mi Router 3C** (R3L) → **OpenWrt** (official) or **Padavan** (community build).

Pick the board at the top — or just hit **Detect** and the app sets it for you —
and it only ever offers the images that are right for that model.

**Languages:** English · [Русский](README.ru.md) · [Türkçe](README.tr.md)

![Xiaomi Flash Studio](docs/screenshot.png)

> ⚠️ Flashing a router can brick it. This tool always makes a full backup first
> and verifies every write, but you still do this at your own risk. Read the
> safety notes below before you start.

## Why I made this

I had a drawer full of cheap Mi 4C routers and wanted them running something
better than the stock firmware across the house. Doing it by hand — rooting the
thing, writing Breed, grafting the right EEPROM so Wi-Fi isn't deaf, fixing the
factory-mode lockout, getting past the `192.168.1.1` clash with the main
router — is fiddly and easy to get wrong. So I wrapped the whole dance in one
window. It does the boring, error-prone parts the same way every time.

## What it does

- **Convert to KeeneticOS 5.2.2** — the community KN-2212 build.
- **Convert to OpenWrt / ImmortalWrt / Padavan** — any image for this hardware.
- **Roll back to stock** (or any full backup you have).
- **Configure an existing KeeneticOS unit** over the CLI (handy when the web
  panel is blocked on the LAN port).
- **Full 16 MB backup** at any time.
- **Install Breed only** (the one-time root + bootloader step), if you just want
  the recovery bootloader.
- **Batch mode** — flash several devices in a row with the same settings; plug
  each one in and continue, skip one or stop whenever you want.
- **Backup manager** — list the backups you've taken (MAC, size, type, date),
  restore one, take a fresh one, or delete one.
- **Post-flash verification** — after the job it re-reads the device and shows,
  on a green/red screen, whether the expected state / hostname / SSID stuck.
- **Model safety check** — before START it checks the device is compatible with
  this tool, and warns or stops you on anything risky.

It keeps each router's **own MAC address and Wi-Fi calibration** (the per-unit
RF-EEPROM) instead of cloning someone else's, so Wi-Fi range stays normal. It
also sets up a clean single SSID with your choice of **WPA2 / WPA2+WPA3 / WPA3**,
turns off WPS and the roaming steering that makes some phones drop off, and sets
the clock/NTP.

## Supported hardware

Two MediaTek **MT7628** families (both 16 MB flash, 2.4 GHz). They share the same
Breed bootloader, but their OS images are **not** interchangeable — a 4C image on
a 3C (or the other way round) bricks the board, so the app keeps them strictly
apart and blocks a cross-flash before it writes anything.

- **Mi Router 4C** — R4CM / KN-1310, plus 4A 100M, R4AC and friends.
  Targets: KeeneticOS 5.2.2, OpenWrt / ImmortalWrt, Padavan.
- **Mi Router 3C** — R3L. There is **no** KeeneticOS port for the 3C, so its
  targets are OpenWrt (the official firmware) and Padavan (a community build).

Don't point it at an AC/gigabit model — different chip.

## Quick start (ready-made build)

1. Download the latest ZIP from the [Releases](../../releases) page and unzip it.
   The `firmware/` folder is already filled in, so there's nothing to hunt for.
2. Run `XiaomiFlashStudio.exe` **as Administrator** (it changes network settings).
3. Plug the router into a **LAN** port of your PC with an Ethernet cable.
4. Pick the wired adapter at the top → **Detect device**.
5. Choose what you want (e.g. *Convert to KeeneticOS*), set the Wi-Fi name and
   password, and press **START**.
6. When it's done, press **Finish & restore my internet**.

Not sure about a step? There's an **ℹ How to** button in the app with a
step-by-step guide for whatever you picked, in all three languages. The window
floats in the background, so you can read a step and use the app at the same time.

### Verify your download (SmartScreen)

The EXE isn't signed with a paid code-signing certificate, so Windows SmartScreen
may warn you on first run — *More info → Run anyway*. To be sure the file is
byte-for-byte the one we built, compare the `.sha256` next to the ZIP; the ZIP
also contains a `SHA256SUMS.txt` with a hash for every file inside. In PowerShell:

```powershell
Get-FileHash .\XiaomiFlashStudio-1.2.0-win64.zip -Algorithm SHA256
```

If it matches the `.sha256` file, the download is intact. Every release is built
from source on this repo's own **GitHub Actions** runner.

## Run from source

```bash
python app.py        # Python 3.x with tkinter + requests, run as Administrator
```

Grab the firmware images once (they aren't stored in the repo):

```powershell
powershell -ExecutionPolicy Bypass -File tools\fetch-firmware.ps1
```

Build the single-file EXE:

```powershell
powershell -ExecutionPolicy Bypass -File build-exe.ps1
```

## Firmware

The release ZIP ships the ready images next to the EXE, and the app picks them up
automatically from the `firmware/` folder — you shouldn't have to browse for
anything:

- **KeeneticOS 5.2.2** (community KN-2212 build) — the 4C's main target.
- **Padavan 3.4.3.9** (MI-4C) — the 4C's alternative custom firmware.
- **OpenWrt 24.10.5** (`xiaomi_miwifi-3c`) — the 3C's official firmware.
- **Padavan** (MI-3C) — the 3C's community build.
- **Stock MiWiFi 2.14.506** (Chinese) — to roll a converted 4C back.

The images aren't committed to this repo (they're third-party builds), but they
**are mirrored on this project's own [`firmware-assets`](../../releases/tag/firmware-assets)
release**, so the download keeps working even if an upstream repo moves or removes
its files. The tool pulls from our mirror first and falls back to the original
sources — the [xiv3r Mi-4C image repo](https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder),
[irisvn Padavan repo](https://github.com/irisvn/Xiaomi-Padavan),
[OpenWrt downloads](https://downloads.openwrt.org) and the
[minax007 Mi-3C Padavan repo](https://github.com/minax007/XIAOMI_MI-3C_Padavan) —
checking the SHA-256 whichever source answers. Running from source?
`tools\fetch-firmware.ps1` downloads the same set. You can still point any field at
your own OpenWrt / ImmortalWrt or backup image instead.

## How it works (short version)

1. **Root** a stock unit over the network with the OpenWRTInvasion exploit, open
   a root shell, and write **Breed** to the bootloader partition (verified).
2. Reboot into **Breed**, take a **full 16 MB backup**.
3. Build/flash the target image. For a 16 MB KeeneticOS image it grafts the
   unit's own EEPROM + provisioning data; for an OS-region image it flashes just
   the firmware and leaves the bootloader and EEPROM alone.
4. Boot the new firmware and **configure it over the CLI**, so the web
   first-run wizard never runs (that wizard wipes the Wi-Fi settings).

Reaching the router over the cable while your main router is also on
`192.168.1.1` is handled with a source-bound socket and a pinned host route; the
tool puts your network back to normal when you press Finish.

## Safety

- Every flash takes a **full backup first** and verifies each write before
  rebooting. Keep that backup — it's your way home.
- Use the right image for **this** hardware. A wrong image can brick the board.
- Don't install official Keenetic OTA updates on a converted unit.
- Keep the router powered during a write.

## Credits & licence

Built on the work of the people who figured the hard parts out: **Breed** by
hackpascal, the **OpenWRTInvasion** exploit, **OpenWrt / ImmortalWrt**, the
**xiv3r** Mi-4C image builder, and the **minax007** Mi-3C Padavan build. See
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

Licensed under **GPL-3.0** — see [LICENSE](LICENSE).

---

<sub>Keywords: Xiaomi Mi Router 4C / 3C firmware flash tool, R4CM KN-1310, R3L,
MT7628, KeeneticOS 5.2.2, OpenWrt, ImmortalWrt, Padavan, Breed bootloader, convert
stock to Keenetic / OpenWrt, Mi Router 3C OpenWrt, Windows GUI, no soldering.</sub>
