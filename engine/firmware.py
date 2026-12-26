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

REPO = "xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder"
DL = "https://github.com/%s/releases/download" % REPO

# slot -> (filename, release tag, sha256 or None, human label)
CATALOG = {
    "keenetic": ("Xiaomi_4C_5.2.2_5.02.C.2.0-1.bin", "kn2212-5.02.C.2.0-1",
                 "5d4274958beff8628e711e9f6af9b8ef2787abeb58567e0ecb4a08b9a2860631",
                 "KeeneticOS 5.2.2 (5.02.C.2.0-1)"),
    "backup": ("Full_Xiaomi_4C_official_EnBreed_dump.bin", "r4cm-breed-0x50000",
               None, "Stock MiWiFi full dump (16 MB, with Breed)"),
}


def url_for(slot):
    fn, tag, _, _ = CATALOG[slot]
    return "%s/%s/%s" % (DL, tag, fn)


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

    def by_name(*words):
        for p in files:
            low = os.path.basename(p).lower()
            if all(w in low for w in words):
                return p
        return None

    # KeeneticOS base
    p = by_name("keenetic") or by_name("5.02.c") or by_name("kn2212")
    if not p:
        for f in files:
            if _is_uimage_at0(f) and os.path.getsize(f) < 15 * 1024 * 1024:
                p = f; break
    if p:
        found["keenetic"] = p

    # Padavan (not shipped by the xiv3r repo; matched if the user adds one)
    p = by_name("padavan")
    if p:
        found["padavan"] = p

    # stock / full dump for rollback
    p = by_name("stock") or by_name("dump") or by_name("miwifi")
    if not p:
        for f in files:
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
    fn, tag, want, label = CATALOG[slot]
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
