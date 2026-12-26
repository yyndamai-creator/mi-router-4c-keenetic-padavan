# Firmware catalogue + local discovery.
#
# The firmware images are NOT kept in the git repo. The open ones (OpenWrt,
# ImmortalWrt) are GPL and could be, but KeeneticOS and the stock MiWiFi dump are
# third-party/proprietary community builds, so we don't commit them. Instead the
# release package ships a 'firmware/' folder next to the program and the GUI
# auto-fills the paths from it - nothing to click. Developers building from source
# run tools/fetch-firmware.ps1 to pull the same files from the public image repo.
#
# Source of the images: https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder

import os
import sys
import hashlib

# Our own release that mirrors every image, so the tool keeps working even if an
# upstream community repo renames or removes its release. This is the first source
# we try; the upstream repo stays as a second source behind it.
_OURS = ("https://github.com/yyndamai-creator/mi-router-4c-keenetic-padavan"
         "/releases/download/firmware-assets/%s")
_GH = "https://github.com/%s/releases/download/%s/%s"

# slot -> (filename, sha256, human label, [mirror urls, most-trusted first]).
# Every slot lists our own mirror first and the upstream repo second; download()
# tries them in order and verifies the sha256 whichever one answers.
CATALOG = {
    "keenetic": (
        "Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin",
        "5d4274958beff8628e711e9f6af9b8ef2787abeb58567e0ecb4a08b9a2860631",
        "KeeneticOS 5.2.2 (5.02.C.2.0-1)",
        [_OURS % "Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin",
         _GH % ("xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder",
                "kn2212-5.02.C.2.0-1", "Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin")]),
    "padavan": (
        "MI-4C_3.4.3.9-099.trx",
        "04b977b6e9a7f2a1ba54ded24270b26d40dfcbbd974a579764ed12063122d1e6",
        "Padavan 3.4.3.9 (MI-4C)",
        [_OURS % "MI-4C_3.4.3.9-099.trx",
         _GH % ("irisvn/Xiaomi-Padavan", "v3.4.3.9", "MI-4C_3.4.3.9-099.trx")]),
    # --- Mi Router 3C (R3L) images. Different board from the 4C: these are only
    #     ever written to a 3C (model_safety blocks a cross-flash). Both are GPL
    #     (OpenWrt official; Padavan from the community MI-3C build), so we mirror
    #     them on our own release and keep upstream as the backup source.
    "openwrt_3c": (
        "openwrt-24.10.5-ramips-mt76x8-xiaomi_miwifi-3c-squashfs-sysupgrade.bin",
        "3f302b4ad58c558b352eee9f6d936604f3c92de761e2e6d741fdc9be10cfcee4",
        "OpenWrt 24.10.5 (Mi 3C)",
        [_OURS % "openwrt-24.10.5-ramips-mt76x8-xiaomi_miwifi-3c-squashfs-sysupgrade.bin",
         "https://downloads.openwrt.org/releases/24.10.5/targets/ramips/mt76x8/"
         "openwrt-24.10.5-ramips-mt76x8-xiaomi_miwifi-3c-squashfs-sysupgrade.bin"]),
    "padavan_3c": (
        "MI-3C_20220514_23387b2.trx",
        "f2d026780c0e1260afb9c5366045ffc65ad26e88bb9ec190b8929fe8b53bc7be",
        "Padavan (Mi 3C)",
        [_OURS % "MI-3C_20220514_23387b2.trx",
         _GH % ("minax007/XIAOMI_MI-3C_Padavan",
                "23387b2", "MI-3C_20220514_23387b2.trx")]),
    "backup": (
        "MiWiFi_4C_2.14.506_Breed_0x50000.bin",
        "2167a35db884c28ef59aac47042bd300f74564acc7f690698f84d2fd0edc5ff0",
        "Stock MiWiFi 2.14.506 (Chinese)",
        [_OURS % "MiWiFi_4C_2.14.506_Breed_0x50000.bin",
         _GH % ("xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder",
                "r4cm-breed-0x50000", "MiWiFi_4C_2.14.506_Breed_0x50000.bin")]),
}


def filename_for(slot):
    return CATALOG[slot][0]


def urls_for(slot):
    return list(CATALOG[slot][3])


def url_for(slot):
    return CATALOG[slot][3][0]


def program_dir():
    """Where the program lives (next to the EXE when frozen, project root in source)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def firmware_dir():
    return os.path.join(program_dir(), "firmware")


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_uimage_at0(path):
    try:
        with open(path, "rb") as f:
            return f.read(4) == b"\x27\x05\x19\x56"
    except Exception:
        return False


def discover():
    """Look in the firmware folder and return {slot: path} for what we can match.
    Release packages ship the exact catalogue names, so a name match wins; the
    size/header heuristics only help when someone drops a renamed file in."""
    d = firmware_dir()
    found = {}
    if not os.path.isdir(d):
        return found
    files = [os.path.join(d, n) for n in os.listdir(d)
             if os.path.isfile(os.path.join(d, n)) and not n.lower().endswith(
                 (".txt", ".md5", ".sha256", ".json"))]

    def exact(slot):
        want = filename_for(slot).lower()
        for p in files:
            if os.path.basename(p).lower() == want:
                return p
        return None

    def by_name(*words):
        for p in files:
            low = os.path.basename(p).lower()
            if any(w in low for w in words):
                return p
        return None

    def take(slot, p):
        """Claim a file for a slot and drop it from the pool, so a later, looser
        fallback (e.g. the 4C '.trx' catch-all) can't grab a file already matched
        to a 3C slot - that cross-up is exactly what bricks a board."""
        if p:
            found[slot] = p
            try:
                files.remove(p)
            except ValueError:
                pass

    # Match the shipped catalogue filenames first; keyword fallbacks are
    # slot-specific so the OS-region images never get mixed up. The 3C images are
    # claimed BEFORE the 4C Padavan's generic '.trx' fallback runs.
    take("keenetic", exact("keenetic") or by_name("keenetic", "5.02.c", "kn2212"))
    take("openwrt_3c", exact("openwrt_3c") or by_name("miwifi-3c", "mt76x8-xiaomi"))
    take("padavan_3c", exact("padavan_3c") or by_name("mi-3c"))
    take("padavan", exact("padavan") or by_name("mi-4c", "padavan", ".trx"))
    p = exact("backup") or by_name("miwifi", "stock", "dump", "2.14", "3.0.")
    if not p:
        for f in files:                       # a user's own 16 MB backup
            if os.path.getsize(f) == 16 * 1024 * 1024:
                p = f; break
    take("backup", p)
    return found


def download(slot, dest_dir, progress=None, log=None):
    """Download a catalogue image into dest_dir and verify its sha256.
    Tries every mirror in turn (our own release first, then upstream), so one
    source going away doesn't break the tool. progress(done, total) is called as
    bytes arrive. Returns the file path."""
    import urllib.request
    if slot not in CATALOG:
        raise ValueError("unknown firmware slot: %s" % slot)
    fn, want, label, urls = CATALOG[slot]
    os.makedirs(dest_dir, exist_ok=True)
    out = os.path.join(dest_dir, fn)
    if os.path.isfile(out) and want and _sha256(out) == want:
        if log: log.ok("%s already present and verified" % label)
        return out

    last_err = None
    for i, url in enumerate(urls):
        where = "mirror" if i == 0 else "backup source %d" % i
        if log: log.step("downloading %s (%s) ..." % (label, where))
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "xiaomi-flash-studio"})
            with urllib.request.urlopen(req, timeout=60) as r, open(out, "wb") as f:
                total = int(r.headers.get("Content-Length", 0))
                done = 0
                while True:
                    chunk = r.read(1 << 16)
                    if not chunk:
                        break
                    f.write(chunk); done += len(chunk)
                    if progress:
                        progress(done, total)
            if want:
                got = _sha256(out)
                if got != want:
                    raise IOError("checksum mismatch (got %s)" % got)
                if log: log.ok("%s downloaded and verified" % label)
            elif log:
                log.ok("%s downloaded" % label)
            return out
        except Exception as e:                       # try the next mirror
            last_err = e
            try:
                if os.path.isfile(out):
                    os.remove(out)
            except OSError:
                pass
            if log: log.warn("%s failed from %s: %s" % (label, where, e))
    raise IOError("could not download %s from any source: %s" % (fn, last_err))
