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

_GH = "https://github.com/%s/releases/download/%s/%s"

# slot -> (url, sha256 or None, human label). The images live in two public
# community repos; each slot points straight at its release asset.
CATALOG = {
    "keenetic": (
        _GH % ("xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder",
               "kn2212-5.02.C.2.0-1", "Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin"),
        "5d4274958beff8628e711e9f6af9b8ef2787abeb58567e0ecb4a08b9a2860631",
        "KeeneticOS 5.2.2 (5.02.C.2.0-1)"),
    "padavan": (
        _GH % ("irisvn/Xiaomi-Padavan", "v3.4.3.9", "MI-4C_3.4.3.9-099.trx"),
        "04b977b6e9a7f2a1ba54ded24270b26d40dfcbbd974a579764ed12063122d1e6",
        "Padavan 3.4.3.9 (MI-4C)"),
    "backup": (
        _GH % ("xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder",
               "r4cm-breed-0x50000", "MiWiFi_4C_2.14.506_Breed_0x50000.bin"),
        "2167a35db884c28ef59aac47042bd300f74564acc7f690698f84d2fd0edc5ff0",
        "Stock MiWiFi 2.14.506 (Chinese)"),
}


def url_for(slot):
    return CATALOG[slot][0]


def filename_for(slot):
    return CATALOG[slot][0].rsplit("/", 1)[-1]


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

    # Match the shipped catalogue filenames first; keyword fallbacks are
    # slot-specific so the three OS-region images never get mixed up.
    p = exact("keenetic") or by_name("keenetic", "5.02.c", "kn2212")
    if p:
        found["keenetic"] = p
    p = exact("padavan") or by_name("padavan", "mi-4c", ".trx")
    if p:
        found["padavan"] = p
    p = exact("backup") or by_name("miwifi", "stock", "dump", "2.14", "3.0.")
    if not p:
        for f in files:                       # a user's own 16 MB backup
            if os.path.getsize(f) == 16 * 1024 * 1024:
                p = f; break
    if p:
        found["backup"] = p
    return found


def download(slot, dest_dir, progress=None, log=None):
    """Download a catalogue image into dest_dir and verify its sha256.
    progress(done, total) is called as bytes arrive. Returns the file path."""
    import urllib.request
    if slot not in CATALOG:
        raise ValueError("unknown firmware slot: %s" % slot)
    url, want, label = CATALOG[slot]
    fn = filename_for(slot)
    os.makedirs(dest_dir, exist_ok=True)
    out = os.path.join(dest_dir, fn)
    if os.path.isfile(out) and want and _sha256(out) == want:
        if log: log.ok("%s already present and verified" % label)
        return out
    if log: log.step("downloading %s ..." % label)
    req = urllib.request.Request(url_for(slot), headers={"User-Agent": "xiaomi-flash-studio"})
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
            os.remove(out)
            raise IOError("checksum mismatch for %s (got %s)" % (fn, got))
        if log: log.ok("%s downloaded and verified" % label)
    elif log:
        log.ok("%s downloaded" % label)
    return out
