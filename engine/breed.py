# Breed web-recovery client (http://192.168.1.1), source-IP bound.
# Form fields confirmed from the device's own /upgrade.html:
#   fullflash: fw_type=fullflash, fullflash_check=1, fullflash_file, skipboot, skipeeprom
#   generic  : fw_type=generic, fw_check/boot_check/eeprom_check + files, flash_layout
#   options  : autoreboot, skipboot, skipeeprom, submit=Upload
#   trigger  : GET /upgrading.html actually writes + reboots.

import re
import time

from . import net, assets

BREED_IP = "192.168.1.1"
PC_IP = "192.168.1.2"


def is_breed(src_ip=PC_IP, timeout=4):
    try:
        r = net.http_session(src_ip).get(f"http://{BREED_IP}/", timeout=timeout)
        return "breed" in r.text.lower(), r.text
    except Exception:
        return False, ""


def model_title(src_ip=PC_IP):
    """Breed shows the board name on its index/about; return any 'Xiaomi ...' line."""
    try:
        r = net.http_session(src_ip).get(f"http://{BREED_IP}/about.html", timeout=5)
        t = r.text
    except Exception:
        t = ""
    m = re.search(r"(Xiaomi[^<\n\"]{0,24})", t, re.I)
    return (m.group(1).strip() if m else "").strip()


def wait_breed(src_ip=PC_IP, tries=40, delay=2, log=None):
    if log: log.step(f"waiting for Breed at {BREED_IP} (via {src_ip}) ...")
    r = net.wait_http(f"http://{BREED_IP}/", src_ip, tries=tries, delay=delay, timeout=4)
    if r and "breed" in r.text.lower():
        if log: log.ok("Breed is ready")
        return True
    if log: log.err("Breed did not answer - hold RESET while powering on, PC IP 192.168.1.2?")
    return False


def backup_full(out_path, src_ip=PC_IP, log=None):
    """Download the whole 16 MB flash through Breed. Verified to be 16 MB."""
    if log: log.step(f"taking a full 16 MB backup -> {out_path}")
    s = net.http_session(src_ip)
    try:
        r = s.get(f"http://{BREED_IP}/backup.html?type=full", timeout=900, stream=True)
        n = 0
        with open(out_path, "wb") as f:
            for chunk in r.iter_content(1 << 16):
                if chunk:
                    f.write(chunk); n += len(chunk)
    except Exception as e:
        if log: log.err(f"backup failed: {e}")
        return False
    if n != assets.FLASH_SIZE:
        if log: log.err(f"backup is not 16 MB ({n} bytes) - UNSAFE, stopping")
        return False
    if log: log.ok(f"backup ok ({n} bytes, md5 {assets.md5(out_path)})")
    return True


def _upload(fields, files, src_ip, log):
    """Returns (ok, body, reached). 'reached' tells the two failure kinds apart:
    the device answered but with an odd page (reached=True, caller can still try
    the trigger - some data clearly got there), vs. the POST never connected at
    all (reached=False - the device was mid-reboot/unreachable, so NOTHING was
    uploaded and triggering a write next would flash whatever Breed already had
    staged, not our image)."""
    s = net.http_session(src_ip)
    try:
        r = s.post(f"http://{BREED_IP}/upload.html", data=fields, files=files, timeout=300)
        body = r.text
    except Exception as e:
        if log: log.err(f"upload failed: {e}")
        return False, "", False
    ok = bool(re.search(r"md5|checksum|confirm|fullflash|firmware", body, re.I))
    if log:
        m = re.search(r"\b([0-9a-f]{32})\b", body)
        log.ok(f"confirm page received" + (f", md5 {m.group(1)}" if m else ""))
    return ok, body, True


def _trigger(src_ip, log):
    if log: log.step("starting the write (upgrading.html) - device writes and reboots ...")
    try:
        net.http_session(src_ip).get(f"http://{BREED_IP}/upgrading.html", timeout=20)
    except Exception:
        pass  # connection drops as it reboots - expected
    if log: log.ok("write triggered; device rebooting (~1-2 min)")


def fullflash(image_path, src_ip=PC_IP, skipboot=True, skipeeprom=False, log=None):
    """Write a full 16 MB image. skipboot keeps the installed Breed (safe).
    skipeeprom=False writes the image's EEPROM (use when the image was built
    with the unit's own EEPROM); True preserves the flash's current EEPROM."""
    ok, _ = assets.check_full_image(image_path)
    if not ok:
        if log: log.err("image is not a 16 MB full image")
        return False
    if log: log.step(f"uploading fullflash image (skipboot={int(skipboot)} "
                     f"skipeeprom={int(skipeeprom)}): {image_path}")
    fields = {"fw_type": "fullflash", "fullflash_check": "1",
              "autoreboot": "1", "submit": "Upload"}
    if skipboot:
        fields["skipboot"] = "1"
    if skipeeprom:
        fields["skipeeprom"] = "1"
    with open(image_path, "rb") as fh:
        files = {"fullflash_file": ("image.bin", fh, "application/octet-stream")}
        ok, _, reached = _upload(fields, files, src_ip, log)
    if not reached:
        if log: log.err("upload never reached the device - NOT triggering a write "
                        "(it was probably mid-reboot; wait for it to settle and retry)")
        return False
    if not ok:
        if log: log.warn("confirm page unexpected; triggering write anyway")
    _trigger(src_ip, log)
    return True


def generic_firmware(fw_path, src_ip=PC_IP, flash_layout="reference",
                     skipboot=True, skipeeprom=True, log=None):
    """Write only the firmware region (OS), preserving bootloader + EEPROM.
    Used for Padavan / OpenWrt sysupgrade/TRX images. flash_layout 'reference'
    = Keenetic 0x50000; 'compact' = 0x40000; 'big' = 0x60000."""
    if log: log.step(f"uploading firmware (layout={flash_layout}): {fw_path}")
    fields = {"fw_type": "generic", "fw_check": "1", "flash_layout": flash_layout,
              "autoreboot": "1", "submit": "Upload"}
    if skipboot:
        fields["skipboot"] = "1"
    if skipeeprom:
        fields["skipeeprom"] = "1"
    with open(fw_path, "rb") as fh:
        files = {"fw_file": ("firmware.bin", fh, "application/octet-stream")}
        ok, _, reached = _upload(fields, files, src_ip, log)
    if not reached:
        if log: log.err("upload never reached the device - NOT triggering a write "
                        "(it was probably mid-reboot; wait for it to settle and retry)")
        return False
    if not ok:
        if log: log.warn("confirm page unexpected; triggering write anyway")
    _trigger(src_ip, log)
    return True


def write_bootloader(breed_image_path, src_ip=PC_IP, log=None):
    """(Re)write the bootloader region only - e.g. install/refresh Breed itself."""
    if log: log.step(f"writing bootloader: {breed_image_path}")
    fields = {"fw_type": "generic", "boot_check": "1", "flash_layout": "reference",
              "skipeeprom": "1", "submit": "Upload"}
    with open(breed_image_path, "rb") as fh:
        files = {"boot_file": ("boot.bin", fh, "application/octet-stream")}
        ok, _, reached = _upload(fields, files, src_ip, log)
    if not reached:
        if log: log.err("upload never reached the device - NOT writing the bootloader")
        return False
    _trigger(src_ip, log)
    return True
