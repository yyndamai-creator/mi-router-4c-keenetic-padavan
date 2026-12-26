# Build a per-unit KeeneticOS 5.2.2 image: graft the unit's OWN RF-EEPROM
# (real MAC + calibration) at 0x40000 and a valid provisioning env at 0x30000
# (to escape Keenetic "factory mode" offline).
#
# Distribution-friendly env sourcing (no bundled secret):
#   * if the unit was EVER on KeeneticOS, its backup holds a genuine env at
#     0x30000 - we reuse the unit's OWN env (no external file, no shared secret).
#   * only a never-Keenetic STOCK unit needs an external env file (donor; carries
#     a secret -> offline/LAN only, do not share). The GUI makes this explicit.

import os

from . import assets

OFF_ENV = 0x30000
OFF_EEPROM = 0x40000
OFF_OS = 0x50000
ENV_LEN = OFF_EEPROM - OFF_ENV           # 64 KB
EEPROM_LEN = OFF_OS - OFF_EEPROM         # 64 KB


def _looks_like_env(block):
    return (b"ndmhwid" in block) or (b"ctrlsum" in block) or (b"servicetag" in block)


def find_eeprom(backup):
    """Return (eeprom_block, where). Keenetic unit: 0x40000; stock: 0x30000."""
    if backup[OFF_EEPROM:OFF_EEPROM + 4] == assets.EEPROM_MAGIC:
        return bytes(backup[OFF_EEPROM:OFF_OS]), "keenetic(0x40000)"
    if backup[OFF_ENV:OFF_ENV + 4] == assets.EEPROM_MAGIC:
        return bytes(backup[OFF_ENV:OFF_EEPROM]), "stock(0x30000)"
    return None, None


def env_from_backup(backup):
    """If the unit was Keenetic, 0x30000 holds a genuine env - return it."""
    if backup[OFF_EEPROM:OFF_EEPROM + 4] == assets.EEPROM_MAGIC:  # EEPROM at 0x40000
        block = bytes(backup[OFF_ENV:OFF_EEPROM])
        if _looks_like_env(block):
            return block
    return None


def build_keenetic_image(base_path, backup_path, out_path,
                         env_path=None, log=None):
    """Returns dict{ok, mac, eeprom_src, env_src, md5, sha256, reason}."""
    res = {"ok": False, "reason": ""}

    ok, why = assets.check_keenetic_base(base_path)
    if not ok:
        res["reason"] = f"KeeneticOS base invalid: {why}"
        return res
    ok, why = assets.check_full_image(backup_path)
    if not ok:
        res["reason"] = f"unit backup invalid: {why}"
        return res

    base = bytearray(open(base_path, "rb").read())
    backup = bytearray(open(backup_path, "rb").read())

    eeprom, esrc = find_eeprom(backup)
    if not eeprom:
        res["reason"] = "no RF-EEPROM (28 76 00 02) found in the unit backup"
        return res
    mac = eeprom[4:10]

    # choose the provisioning env
    env = None
    env_src = ""
    if env_path:
        ok, why = assets.check_env_template(env_path)
        if not ok:
            res["reason"] = f"env file invalid: {why}"
            return res
        env = open(env_path, "rb").read()
        env_src = "external file (donor secret - offline/LAN only)"
    else:
        env = env_from_backup(backup)
        if env:
            env_src = "unit's own backup (0x30000) - no external secret"
        else:
            res["reason"] = ("this unit was never on KeeneticOS, so its backup has no "
                             "provisioning env. Supply an env file (0x30000, 64 KB).")
            return res

    out = bytearray(base)
    out[OFF_ENV:OFF_EEPROM] = env
    out[OFF_EEPROM:OFF_OS] = eeprom

    if out[OFF_EEPROM:OFF_EEPROM + 4] != assets.EEPROM_MAGIC:
        res["reason"] = "built image EEPROM invalid (magic missing)"
        return res
    if len(out) != assets.FLASH_SIZE:
        res["reason"] = f"built image not 16 MB ({len(out)})"
        return res

    if os.path.exists(out_path):
        res["reason"] = f"output already exists: {out_path}"
        return res
    open(out_path, "wb").write(out)

    res.update(ok=True,
               mac=":".join(f"{x:02x}" for x in mac),
               eeprom_src=esrc, env_src=env_src,
               md5=assets.md5(out_path), sha256=assets.sha256(out_path))
    if log:
        log.ok(f"image built: MAC {res['mac']}, EEPROM {esrc}, env: {env_src}")
        log.info(f"  md5 {res['md5']}")
    return res
