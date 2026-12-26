# Locate bundled assets (works both from source and from a PyInstaller one-file EXE)
# and resolve the user-supplied firmware images. No secret is ever bundled.

import os
import sys
import hashlib

FLASH_SIZE = 16 * 1024 * 1024
UIMAGE_MAGIC = bytes([0x27, 0x05, 0x19, 0x56])     # KeeneticOS / uImage
EEPROM_MAGIC = bytes([0x28, 0x76, 0x00, 0x02])     # RF-EEPROM block


def base_dir():
    """Directory that holds the 'assets' folder, in source or frozen builds."""
    if getattr(sys, "frozen", False):
        return sys._MEIPASS  # PyInstaller unpack dir
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def asset(*parts):
    return os.path.join(base_dir(), "assets", *parts)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def md5(path_or_bytes):
    h = hashlib.md5()
    if isinstance(path_or_bytes, (bytes, bytearray)):
        h.update(path_or_bytes)
    else:
        with open(path_or_bytes, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


# ----- bundled (public) assets ----------------------------------------------

def exploit_dir():
    return asset("exploit")


def breed_image():
    return asset("breed", "breed-recovery.bin")


def have_exploit_assets():
    need = ["busybox-mipsel", "dropbearStaticMipsel.tar.bz2",
            "script.sh", "speedtest_urls_template.xml"]
    return all(os.path.isfile(os.path.join(exploit_dir(), n)) for n in need)


# ----- user firmware validation ---------------------------------------------

def keenetic_kind(path):
    """Classify a KeeneticOS image:
      'full'     - a 16 MB flash image with the uImage at 0x50000 (we graft the
                   unit's own EEPROM and write the whole chip);
      'firmware' - an OS-region image that starts with the uImage (the community
                   build flashed through Breed's Generic -> Firmware, which keeps
                   the bootloader and EEPROM in place);
      None       - not a KeeneticOS image.
    """
    if not path or not os.path.isfile(path):
        return None
    sz = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(4)
        if sz == FLASH_SIZE:
            f.seek(0x50000)
            if f.read(4) == UIMAGE_MAGIC:
                return "full"
        if head == UIMAGE_MAGIC and 0x80000 <= sz <= FLASH_SIZE:
            return "firmware"
    return None


def check_keenetic_base(path):
    """Accept either a 16 MB full image or an OS-region KeeneticOS image."""
    if not path or not os.path.isfile(path):
        return False, "file not found"
    k = keenetic_kind(path)
    if k == "full":
        return True, "16 MB full image"
    if k == "firmware":
        return True, "KeeneticOS image (keeps boot+EEPROM)"
    return False, "not a KeeneticOS image (uImage missing)"


def check_env_template(path):
    """Keenetic provisioning env block: exactly 64 KB. Optional; carries a secret."""
    if not path:
        return False, "not provided"
    if not os.path.isfile(path):
        return False, "file not found"
    sz = os.path.getsize(path)
    if sz != 0x10000:
        return False, f"not 64 KB ({sz} bytes)"
    return True, "ok"


def check_openwrt(path):
    """An OpenWrt sysupgrade image for the 3C: a uImage-headed OS-region image
    (same shape as a KeeneticOS firmware image). Breed writes it to the firmware
    region with the reference layout, keeping the bootloader + EEPROM."""
    if not path or not os.path.isfile(path):
        return False, "file not found"
    k = keenetic_kind(path)   # the uImage/OS-region check is the same
    if k in ("full", "firmware"):
        return True, "OpenWrt image (uImage)"
    return False, "not an OpenWrt image (uImage header missing)"


def check_padavan(path):
    """A Padavan/trx image for MT7628. We accept a non-empty binary <= flash size;
    Padavan images are not fixed 16 MB. Breed validates the real layout on write."""
    if not path or not os.path.isfile(path):
        return False, "file not found"
    sz = os.path.getsize(path)
    if sz == 0 or sz > FLASH_SIZE:
        return False, f"suspicious size ({sz} bytes)"
    with open(path, "rb") as f:
        head = f.read(4)
    # common headers: TRX ('HDR0'), uImage, or a raw sysupgrade
    kinds = {b"HDR0": "trx", UIMAGE_MAGIC: "uImage"}
    return True, kinds.get(head, "raw/sysupgrade")


def restore_kind(path):
    """Classify an image for the rollback/restore slot:
      'full'     - a 16 MB flash image (a backup or a per-unit dump);
      'firmware' - an OS-region image starting with the uImage (a stock MiWiFi or
                   other OS image flashed through Breed's Generic -> Firmware);
      None       - neither.
    """
    if not path or not os.path.isfile(path):
        return None
    sz = os.path.getsize(path)
    if sz == FLASH_SIZE:
        return "full"
    with open(path, "rb") as f:
        if f.read(4) == UIMAGE_MAGIC and 0x80000 <= sz < FLASH_SIZE:
            return "firmware"
    return None


def check_full_image(path):
    """Accept a 16 MB backup/dump or an OS-region stock image."""
    if not path or not os.path.isfile(path):
        return False, "file not found"
    k = restore_kind(path)
    if k == "full":
        return True, "16 MB full image"
    if k == "firmware":
        return True, "stock/OS image (keeps boot+EEPROM)"
    return False, "not a restorable image"


def read_eeprom_mac(path):
    """Read the device MAC out of a full backup. The RF-EEPROM block (magic
    28 76 00 02, MAC at +4) sits at 0x30000 on a stock Xiaomi dump and at 0x40000
    on an already-Keenetic one. Returns 'aa:bb:cc:dd:ee:ff' or None."""
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, "rb") as f:
            for off in (0x40000, 0x30000):
                f.seek(off)
                head = f.read(10)
                if len(head) >= 10 and head[:4] == EEPROM_MAGIC:
                    return ":".join("%02x" % b for b in head[4:10])
    except Exception:
        return None
    return None


def image_info(path):
    """Describe a file for the backup manager: kind, size, and the MAC if it is a
    full backup. kind is 'full' / 'firmware' / 'other'."""
    info = {"path": path, "size": 0, "kind": "other", "mac": None}
    try:
        info["size"] = os.path.getsize(path)
    except OSError:
        return info
    k = restore_kind(path)
    info["kind"] = k or "other"
    if info["size"] == FLASH_SIZE:
        info["mac"] = read_eeprom_mac(path)
    return info
