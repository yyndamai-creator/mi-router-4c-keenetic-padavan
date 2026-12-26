# High-level orchestration. Each flow is a plain function that takes a Logger and
# returns True/False; the GUI runs it in a background thread. Every destructive
# flow ALWAYS takes a full backup first.

import os
import time

from . import net, device, exploit, breed, imagebuild, keenetic, assets
from .rootshell import RootTelnet

# The GUI sets this to a callable () -> bool: it shows the illustrated "enter
# Breed by hand" modal and returns True when the user confirms, False to cancel.
# Left None by headless/CLI callers (they just wait for Breed).
MANUAL_BREED_PROMPT = None
# The GUI sets this to show a clear "couldn't log in -> factory-reset" help window
# when the unit's admin password isn't known. Informational (no return value).
# Left None by headless/CLI callers.
LOGIN_FAILED_PROMPT = None


def _stamp():
    return time.strftime("%Y%m%d-%H%M%S")


# ---------------------------------------------------------------- Breed install

def install_breed_on_stock(adapter, router_pass, log):
    """Root a stock Xiaomi over Wi-Fi/cable, write Breed to the Bootloader, verify,
    and reboot into Breed. No reset button needed."""
    log.step("STAGE: install Breed on stock Xiaomi")
    net.set_static(adapter, device.STOCK_PC)
    if not exploit.root_device(device.STOCK_IP, device.STOCK_PC, router_pass, log=log):
        return False

    log.step("staging busybox + pushing Breed over the root shell")
    try:
        t = RootTelnet(device.STOCK_IP, device.STOCK_PC, log=log)
    except Exception as e:
        log.err(f"root telnet failed: {e}")
        return False

    mtd = t.proc_mtd()
    if "Bootloader" not in mtd:
        log.err(f"no 'Bootloader' mtd partition found: {list(mtd)}")
        t.close(); return False

    breed_path = assets.breed_image()
    if not t.push_file(breed_path, "/tmp/breed.bin", verify=True):
        log.err("Breed image did not transfer intact - aborting (no write)")
        t.close(); return False

    log.step("writing Breed to the Bootloader partition")
    out = t.mtd_write("/tmp/breed.bin", "Bootloader")
    log.info(out.strip()[-200:] if out.strip() else "(mtd write issued)")

    # verify: read back the first len(breed) bytes and compare md5
    import hashlib
    blen = os.path.getsize(breed_path)
    rb = "/tmp/breed_rb.bin"
    t.run(f"dd if=/dev/{mtd['Bootloader'][0]} of={rb} bs={blen} count=1 2>/dev/null", 6)
    rb_md5 = t.md5(rb)
    local_md5 = hashlib.md5(open(breed_path, "rb").read()).hexdigest()
    if rb_md5 != local_md5:
        log.err(f"Breed readback mismatch (flash={rb_md5} file={local_md5}) - NOT rebooting")
        t.close(); return False
    log.ok("Breed written and verified in flash")

    log.step("rebooting into Breed ...")
    t.reboot()
    t.close()

    net.set_static(adapter, breed.PC_IP)
    net.pin_host_route(adapter, breed.BREED_IP)
    return breed.wait_breed(breed.PC_IP, tries=60, delay=2, log=log)


def ensure_breed(adapter, router_pass, log):
    """Make sure the device is sitting in Breed. Stock -> auto via exploit.
    Already-flashed (Keenetic/Padavan) -> ask the user to enter Breed by hand."""
    st = device.detect(adapter, log)
    if st["state"] == "breed":
        net.set_static(adapter, breed.PC_IP)
        net.pin_host_route(adapter, breed.BREED_IP)
        return breed.wait_breed(breed.PC_IP, tries=10, delay=1, log=log)
    if st["state"] == "stock":
        if not st["supported"]:
            log.warn(f"model '{st['model']}' is not in the known MT7628 list - "
                     f"the bundled Breed may be wrong. Continue only if you are sure.")
        return install_breed_on_stock(adapter, router_pass, log)
    # keenetic / padavan / ghost / unknown -> needs manual Breed entry
    log.warn("This device is not stock, so Breed cannot be installed over the network.")
    log.warn(">>> Enter Breed BY HAND: unplug power, hold the RESET button, plug power")
    log.warn(">>> back in, keep holding RESET ~5-8 s until the LED blinks, then release.")
    log.warn(">>> PC cable in a LAN port, PC IP will be set to 192.168.1.2.")
    # the GUI installs a prompt here: an illustrated modal with a Continue button,
    # so the user isn't left reading log lines. It blocks until they confirm (or
    # cancel). Headless/CLI callers leave the hook None and we just wait.
    if MANUAL_BREED_PROMPT is not None:
        if not MANUAL_BREED_PROMPT():
            log.warn("cancelled - Breed entry not confirmed.")
            return False
    net.set_static(adapter, breed.PC_IP)
    net.pin_host_route(adapter, breed.BREED_IP)
    return breed.wait_breed(breed.PC_IP, tries=120, delay=2, log=log)


# ---------------------------------------------------------------- backup

def backup_now(adapter, out_path, log):
    net.set_static(adapter, breed.PC_IP)
    net.pin_host_route(adapter, breed.BREED_IP)
    if not breed.wait_breed(breed.PC_IP, tries=20, delay=2, log=log):
        return False
    return breed.backup_full(out_path, breed.PC_IP, log)


# ---------------------------------------------------------------- to KeeneticOS

def _wait_cli_ready(log, timeout=300):
    """Wait for the KeeneticOS CLI to be ready to configure, and say HOW.
    Returns "login"  -> the real login banner is up. This is the state whose
                        config PERSISTS: a re-flash has reloaded its saved config
                        and password, so logging in and saving sticks. ALWAYS the
                        state we want.
            "open"   -> last resort: only a bare firstboot '(config)>' was ever
                        seen, right up to the timeout (never a login). Configuring
                        here may NOT persist -> caller warns and the user re-runs.
            None     -> never answered at all.

    Right after a firmware write the unit answers telnet on a FIRSTBOOT '(config)>'
    console whose config is NOT saved; the unit then either switches that same
    session to 'Login:' (fast units) or reboots once more and comes back at
    'Login:' (slower units — this can take a couple of minutes). So the firstboot
    '(config)>' always means "keep waiting"; only 'Login:' is the go signal. An
    earlier build gave up on the firstboot console after 60 s and wrote settings
    that the next reboot threw away — now we wait the whole timeout for 'Login:'."""
    ready = None
    deadline = time.time() + timeout
    first_seen = None
    while time.time() < deadline:
        if net.port_open(breed.BREED_IP, 23, breed.PC_IP, 3):
            banner = keenetic.peek_banner(breed.BREED_IP, breed.PC_IP, 4)
            if "ogin:" in banner.lower():
                ready = "login"
                break
            if ">" in banner:
                if first_seen is None:
                    first_seen = time.time()
                    if log:
                        log.step("firstboot CLI seen - waiting for the real login "
                                 "(the firstboot console does not save) ...")
                # absolute last resort: the firstboot console never gave way to a
                # login for the whole wait (rare) -> try it, caller will warn
                elif time.time() - first_seen >= timeout - 24:
                    ready = "open"
                    break
        time.sleep(4)
    return ready


def convert_to_keenetic(adapter, out_dir, base_path, env_path, router_pass,
                        cfg, log):
    """cfg: dict(ssid, wifi_pass, hostname, mode, channel, admin_pass,
    uplink, uplink_ssid, uplink_pass). env_path may be None (reused from backup
    if the unit was ever Keenetic)."""
    kind = assets.keenetic_kind(base_path)
    if kind is None:
        log.err("KeeneticOS base image invalid: uImage missing"); return False
    log.info(f"KeeneticOS image type: {kind}")

    if not ensure_breed(adapter, router_pass, log):
        return False

    backup = os.path.join(out_dir, f"backup-{_stamp()}.bin")
    if not breed.backup_full(backup, breed.PC_IP, log):
        return False

    if kind == "full":
        # Full 16 MB image: graft this unit's own EEPROM + env, write the chip.
        img = os.path.join(out_dir, f"keenetic-ready-{_stamp()}.bin")
        r = imagebuild.build_keenetic_image(base_path, backup, img, env_path, log)
        if not r["ok"]:
            log.err(f"image build failed: {r['reason']}")
            return False
        if not breed.fullflash(img, breed.PC_IP, skipboot=True, skipeeprom=False, log=log):
            return False
    else:
        # OS-region image: write just the firmware (Generic -> Firmware), keeping
        # the bootloader and the unit's own EEPROM. This is the community method.
        if not breed.generic_firmware(base_path, breed.PC_IP, flash_layout="reference",
                                      skipboot=True, skipeeprom=True, log=log):
            return False

    log.step("waiting for KeeneticOS to boot (telnet 23) ...")
    net.set_static(adapter, breed.PC_IP)
    net.pin_host_route(adapter, breed.BREED_IP)
    ready = _wait_cli_ready(log)
    if ready is None:
        log.warn("the KeeneticOS CLI never settled; the unit may still be booting. "
                 "You can run 'Configure' once it answers.")
        return True
    if ready == "open":
        log.warn("only the firstboot console answered (no login). Applying anyway, "
                 "but if the settings don't stick, run 'Configure' once the unit "
                 "has fully booted.")

    log.step("configuring over the Keenetic CLI (no web wizard -> no Wi-Fi wipe)")
    try:
        # Re-flash keeps the old config + its admin password, so log in with the
        # real passwords FIRST (empty last); KeeneticCli opens a fresh connection
        # per candidate so a wrong try can't desync the next.
        cli = keenetic.KeeneticCli(breed.BREED_IP, "", breed.PC_IP, log=log,
                                   passwords=[cfg.get("admin_pass") or "", router_pass or "", ""])
        if not cli.authed:
            # could not log in (this unit already had an admin password we don't
            # know). Don't run apply on a dead session (it just resets the socket) —
            # stop cleanly and tell the user what to do.
            cli.close()
            log.err("could not log in to KeeneticOS — the settings were NOT applied. "
                    "This unit already has an admin password. Type that CURRENT "
                    "password in 'Stock router password' and run Convert (or "
                    "Configure) again. If you don't know it, factory-reset the unit "
                    "first (hold RESET ~10 s while it is powered on), then retry.")
            if LOGIN_FAILED_PROMPT is not None:
                LOGIN_FAILED_PROMPT()
            return True
        cli.apply(cfg["ssid"], cfg["wifi_pass"], cfg["hostname"],
                  mode=cfg.get("mode", "router"), channel=cfg.get("channel", "1"),
                  admin_pass=cfg.get("admin_pass"), uplink=cfg.get("uplink", "wired"),
                  uplink_ssid=cfg.get("uplink_ssid"), uplink_pass=cfg.get("uplink_pass"),
                  security=cfg.get("security", "wpa2"))
        chk = cli.read_wifi()
        cli.close()
        log.ok(f"verified: hostname={chk['hostname']} ssid={chk['ssid']}")
    except Exception as e:
        log.err(f"configuration step failed: {e} (you can retry with 'Configure')")
    log.ok("DONE: unit is on KeeneticOS 5.2.2")
    return True


# ---------------------------------------------------------------- to Padavan

def convert_to_padavan(adapter, out_dir, padavan_path, router_pass,
                       flash_layout="reference", log=None):
    ok, kind = assets.check_padavan(padavan_path)
    if not ok:
        log.err(f"Padavan image invalid: {kind}"); return False
    log.info(f"Padavan image type: {kind}")

    if not ensure_breed(adapter, router_pass, log):
        return False

    backup = os.path.join(out_dir, f"backup-{_stamp()}.bin")
    if not breed.backup_full(backup, breed.PC_IP, log):
        return False

    sz = os.path.getsize(padavan_path)
    if sz == assets.FLASH_SIZE:
        # full image: keep the unit's own EEPROM + Breed
        breed.fullflash(padavan_path, breed.PC_IP, skipboot=True, skipeeprom=True, log=log)
    else:
        # OS-only image: write firmware region, preserve bootloader + EEPROM
        breed.generic_firmware(padavan_path, breed.PC_IP, flash_layout=flash_layout,
                               skipboot=True, skipeeprom=True, log=log)
    log.ok("DONE: Padavan written. Finish setup in Padavan's own web UI "
           "(default usually http://192.168.1.1).")
    return True


# ---------------------------------------------------------------- to OpenWrt (3C)

def convert_to_openwrt(adapter, out_dir, image_path, router_pass, log=None):
    """Write an OpenWrt sysupgrade image through Breed (OS region only, keeping the
    bootloader + EEPROM). Used for the Mi Router 3C, which has no KeeneticOS port.
    The sysupgrade image is a uImage; Breed's 'reference' layout places it right."""
    k = assets.keenetic_kind(image_path)   # uImage check doubles for OpenWrt
    if k is None:
        log.err("OpenWrt image invalid: uImage header missing"); return False
    log.info(f"OpenWrt image type: {k}")

    if not ensure_breed(adapter, router_pass, log):
        return False

    backup = os.path.join(out_dir, f"backup-{_stamp()}.bin")
    if not breed.backup_full(backup, breed.PC_IP, log):
        return False

    if not breed.generic_firmware(image_path, breed.PC_IP, flash_layout="reference",
                                  skipboot=True, skipeeprom=True, log=log):
        return False
    log.ok("DONE: OpenWrt written. On first boot it serves http://192.168.1.1 "
           "(set a password there); LuCI is the web UI.")
    return True


# ---------------------------------------------------------------- rollback

def rollback_to_stock(adapter, out_dir, backup_path, pure_stock, router_pass, log):
    kind = assets.restore_kind(backup_path)
    if kind is None:
        log.err("restore image invalid (need a 16 MB backup or an OS image)")
        return False
    log.info(f"restore image type: {kind}")

    if not ensure_breed(adapter, router_pass, log):
        return False

    safety = os.path.join(out_dir, f"pre-rollback-{_stamp()}.bin")
    breed.backup_full(safety, breed.PC_IP, log)

    if kind == "full":
        # A full 16 MB backup/dump carries the real EEPROM. pure_stock also writes
        # the stock bootloader (removes Breed); otherwise keep Breed (recoverable).
        breed.fullflash(backup_path, breed.PC_IP,
                        skipboot=(not pure_stock), skipeeprom=False, log=log)
    else:
        # An OS-region stock image (e.g. Chinese MiWiFi): write the firmware only
        # and keep the bootloader + EEPROM. pure_stock does not apply here.
        breed.generic_firmware(backup_path, breed.PC_IP, flash_layout="reference",
                               skipboot=True, skipeeprom=True, log=log)
    log.ok("DONE: image restored." + ("" if pure_stock else " Breed kept for future flashing."))
    return True


# ---------------------------------------------------------------- (re)configure

def configure_keenetic(adapter, admin_pass, cfg, log):
    """Re-apply the clean config to an already-running KeeneticOS unit (reaches it
    over the cable past the home-gateway .1 clash)."""
    net.set_static(adapter, breed.PC_IP)
    net.pin_host_route(adapter, breed.BREED_IP)
    if not net.port_open(breed.BREED_IP, 23, breed.PC_IP, 4):
        log.err("telnet 23 not reachable at 192.168.1.1 over the cable.")
        return False
    try:
        cli = keenetic.KeeneticCli(breed.BREED_IP, admin_pass, breed.PC_IP, log=log,
                                   passwords=[admin_pass or "", cfg.get("admin_pass") or "", ""])
        if not cli.authed:
            cli.close()
            log.err("could not log in — type the unit's CURRENT admin password in "
                    "'Stock router password' and try again.")
            if LOGIN_FAILED_PROMPT is not None:
                LOGIN_FAILED_PROMPT()
            return False
        cli.apply(cfg["ssid"], cfg["wifi_pass"], cfg["hostname"],
                  mode=cfg.get("mode", "router"), channel=cfg.get("channel", "1"),
                  admin_pass=cfg.get("admin_pass") or admin_pass,
                  uplink=cfg.get("uplink", "wired"),
                  uplink_ssid=cfg.get("uplink_ssid"), uplink_pass=cfg.get("uplink_pass"),
                  security=cfg.get("security", "wpa2"))
        chk = cli.read_wifi()
        cli.close()
        log.ok(f"verified: hostname={chk['hostname']} ssid={chk['ssid']}")
        return True
    except Exception as e:
        log.err(f"configure failed: {e}")
        return False


def restore_network(adapter, log=None):
    """Undo the host-route pin + static IP so the PC's internet comes back."""
    net.unpin_host_route(breed.BREED_IP)
    net.set_dhcp(adapter)
    if log: log.ok("PC network restored to DHCP (internet back).")


# ---------------------------------------------------------------- verification

def verify_device(adapter, target, cfg=None, log=None):
    """Re-check the router after a flash and return a result the GUI can show as a
    pass/fail card. Does NOT change anything on the device.
    Returns {'ok': bool, 'state': str, 'checks': [(label, ok, detail), ...]}."""
    cfg = cfg or {}
    if log: log.step("verifying the result ...")
    st = device.detect(adapter, log)
    state = st["state"]

    want = {"keenetic": "keenetic", "padavan": "padavan",
            "padavan_3c": "padavan", "openwrt_3c": "openwrt",
            "breed": "breed"}.get(target)
    # A freshly flashed unit reboots once after the first config, and Breed (the
    # bootloader) holds 192.168.1.1 for a few seconds on every boot - so a probe
    # fired right after the flash can catch Breed mid-reboot and cry wolf. If we
    # wanted an OS and got a boot-transient state, wait for it to settle. Stays
    # on the .1 subnet (fast, doesn't re-switch to the stock subnet each time).
    if want in ("keenetic", "padavan", "openwrt") and state != want and \
            state in ("breed", "unknown", "ghost"):
        if log: log.step(f"{want} may still be booting - waiting for it to settle ...")
        net.set_static(adapter, device.LAN_PC)
        net.pin_host_route(adapter, device.LAN_IP)
        for _ in range(18):          # up to ~90 s
            time.sleep(5)
            kind, detail = device._probe_lan(device.LAN_PC)
            if kind == want:
                state = kind
                st["state"] = kind
                st["detail"] = f"settled after reboot; {detail}"
                if log: log.ok(f"{kind.upper()} is up now ({detail})")
                break

    checks = []
    # rollback can land on stock/keenetic/padavan/breed depending on the image;
    # backup/configure don't change the running firmware.
    if want:
        checks.append((f"Device is running {want.capitalize()}",
                       state == want, f"detected: {state}"))
    else:
        checks.append(("Device answers on the cable",
                       state not in ("unknown", "ghost"), f"detected: {state}"))

    if state == "ghost":
        checks.append(("Not a ghost / half-written flash", False,
                       "recovery needed - restore a backup via Breed"))

    # for KeeneticOS, read back the live config and compare to what we asked for
    if target in ("keenetic", "configure") and state == "keenetic":
        try:
            admin = (cfg.get("admin_pass") or "")
            cli = keenetic.KeeneticCli(breed.BREED_IP, admin, breed.PC_IP, log=None,
                                       passwords=[admin, ""])
            w = cli.read_wifi()
            cli.close()
            if cfg.get("hostname"):
                checks.append(("Hostname applied",
                               w["hostname"] == cfg["hostname"],
                               f"{w['hostname'] or '?'} (wanted {cfg['hostname']})"))
            if cfg.get("ssid"):
                checks.append(("Wi-Fi name (SSID) applied",
                               w["ssid"] == cfg["ssid"],
                               f"{w['ssid'] or '?'} (wanted {cfg['ssid']})"))
        except Exception as e:
            checks.append(("Could read the live config", False, str(e)))

    ok = all(c[1] for c in checks) if checks else False
    if log:
        (log.ok if ok else log.warn)(
            "verification: " + ("all checks passed" if ok else "some checks need a look"))
    return {"ok": ok, "state": state, "model": st.get("model", ""), "checks": checks}


# ---------------------------------------------------------------- model safety

# Which board family each firmware target belongs to, and a human name for it.
_TARGET_FAMILY = {"keenetic": "4c", "padavan": "4c",
                  "openwrt_3c": "3c", "padavan_3c": "3c"}
_TARGET_NAME = {"keenetic": "KeeneticOS", "padavan": "Padavan (4C)",
                "openwrt_3c": "OpenWrt", "padavan_3c": "Padavan (3C)"}


def _family_targets_text(fam):
    """Human list of the OS targets valid for a family, e.g. 'OpenWrt, Padavan'."""
    return ", ".join(_TARGET_NAME.get(t, t)
                     for t in device.FAMILIES.get(fam, {}).get("targets", ()))


def model_safety(adapter, target, log=None):
    """Before a flash, judge whether the connected board can safely take this image.
    Returns {'level': 'ok'|'warn'|'block', 'model': str, 'state': str, 'msg': str}.
    'warn' = proceed only with an explicit confirm; 'block' = don't flash.

    The key job is the FAMILY gate: an OS image for one board (4C KeeneticOS, 3C
    OpenWrt, ...) written to another board bricks it, so a cross-family target is a
    hard block, never a warning."""
    st = device.detect(adapter, log)
    state, model = st["state"], (st.get("model") or "")
    fam = st.get("family")
    # Actions that don't write a firmware region are always fine.
    if target in ("backup", "configure"):
        return {"level": "ok", "model": model, "state": state, "msg": ""}
    if state == "unknown":
        return {"level": "block", "model": model, "state": state,
                "msg": "No router answered on the cable. Check the cable/power, or "
                       "enter Breed by hand, then detect again."}
    if state == "ghost":
        return {"level": "warn", "model": model, "state": state,
                "msg": "The flash looks half-written (ghost). Restoring a backup is "
                       "safer than writing a new firmware."}

    want_fam = _TARGET_FAMILY.get(target)   # None for rollback/breed (board-agnostic)

    if state == "stock":
        up = model.upper()
        if not any(k in up for k in device.KNOWN_MT7628):
            return {"level": "warn", "model": model, "state": state,
                    "msg": f"Model '{model}' is not in the known MT7628 list "
                           f"({', '.join(sorted(device.KNOWN_MT7628))}). The bundled "
                           f"Breed/images may be wrong for it - continue only if you "
                           f"are sure this is an MT7628 board."}
        # Known board: an OS image from the WRONG family would brick it.
        if want_fam and fam and want_fam != fam:
            return {"level": "block", "model": model, "state": state,
                    "msg": f"This is a {device.FAMILIES[fam]['label']} ({model}). "
                           f"'{_TARGET_NAME.get(target, target)}' is built for another "
                           f"model and would brick this one. For this board use: "
                           f"{_family_targets_text(fam)}."}

    if state == "breed":
        title = breed.model_title(breed.PC_IP) or model
        fam_b = device.family_of_breed_title(title)
        if want_fam and fam_b and want_fam != fam_b:
            return {"level": "block", "model": title, "state": state,
                    "msg": f"Breed reports '{title}' (a {device.FAMILIES[fam_b]['label']}). "
                           f"'{_TARGET_NAME.get(target, target)}' is for another model "
                           f"and would brick it. For this board use: "
                           f"{_family_targets_text(fam_b)}."}
        if want_fam and not fam_b:
            return {"level": "warn", "model": title, "state": state,
                    "msg": f"Breed is up but the exact model couldn't be read from its "
                           f"banner ('{title}'). Make SURE the {_TARGET_NAME.get(target, target)} "
                           f"image is for THIS router - a 4C image bricks a 3C and the "
                           f"other way round."}
        return {"level": "ok", "model": title, "state": state, "msg": ""}

    return {"level": "ok", "model": model, "state": state, "msg": ""}
