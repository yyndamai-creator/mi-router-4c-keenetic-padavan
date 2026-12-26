# Detect what firmware the cabled router is currently running, and identify the
# model. Sets the PC's wired IP to the right subnet for each probe and never
# trusts the default route (home gateway is often 192.168.1.1 too).

import re

from . import net

# Board families. Each lists the stock model strings it answers to and which
# firmware targets are valid for it. The same MT7628 Breed (assets/breed) runs on
# every board here (hackpascal's universal breed-mt7688-reset38, GPIO#38 reset),
# so Breed install is shared - but the OS images are NOT: a 4C image on a 3C (or
# the other way round) bricks the unit, so a target is never offered or written
# outside its own family. model_safety() enforces this before any write.
FAMILIES = {
    "4c": {
        "label": "Mi Router 4C / 4A",
        "models": ("R4CM", "R4AC", "R4AV2", "R4A", "RA50", "R4C"),
        "targets": ("keenetic", "padavan"),
    },
    "3c": {
        # Mi Router 3C reports hardware "R3L". NOT the Mi Router 3 (R3/R3D, MT7620)
        # or 3 Pro (R3P) - those are different silicon and must never match here.
        "label": "Mi Router 3C",
        "models": ("R3L",),
        "targets": ("openwrt_3c", "padavan_3c"),
    },
}

# Union of every family's models - "is this an MT7628 board we know at all?"
KNOWN_MT7628 = {m for f in FAMILIES.values() for m in f["models"]}


def family_of(model):
    """Map a stock init_info model string to a family key ('4c'/'3c'), or None.
    Longer, more specific codes are tested first so 'R4C' never shadows 'R4CM'
    and 'R3L' is matched exactly (a bare 'R3' must not catch the 3C)."""
    up = (model or "").upper()
    best = None
    for fam, spec in FAMILIES.items():
        for m in spec["models"]:
            if m in up and (best is None or len(m) > best[1]):
                best = (fam, len(m))
    return best[0] if best else None


def family_of_breed_title(title):
    """Guess the family from Breed's board banner (used when the unit is already
    in Breed, so there is no stock init_info to read). Returns '4c'/'3c'/None."""
    t = (title or "").upper()
    if "3C" in t or "R3L" in t:
        return "3c"
    if any(k in t for k in ("4C", "R4", "4A", "SEDY", "KN-13", "KN-14")):
        return "4c"
    return None


def targets_for_family(fam):
    return list(FAMILIES.get(fam, {}).get("targets", ()))

STOCK_IP = "192.168.31.1"
STOCK_PC = "192.168.31.2"
LAN_IP = "192.168.1.1"
LAN_PC = "192.168.1.2"


def _probe_stock(src_ip):
    s = net.http_session(src_ip)
    try:
        r = s.get(f"http://{STOCK_IP}/cgi-bin/luci/web", timeout=5)
        if "deviceId" not in r.text:
            return None
    except Exception:
        return None
    info = {"model": "", "rom": "", "inited": "", "bound": ""}
    try:
        j = s.get(f"http://{STOCK_IP}/cgi-bin/luci/api/xqsystem/init_info", timeout=5).json()
        info["model"] = str(j.get("model") or j.get("hardware") or "")
        info["rom"] = str(j.get("romversion") or "")
        info["inited"] = str(j.get("inited"))
        info["bound"] = str(j.get("bound"))
    except Exception:
        pass
    return info


def _probe_lan(src_ip):
    """Return ('breed'|'keenetic'|'padavan'|'ghost'|None, detail)."""
    s = net.http_session(src_ip)
    # Breed?
    try:
        r = s.get(f"http://{LAN_IP}/", timeout=4)
        if "breed" in r.text.lower():
            m = re.search(r"(Xiaomi[^<\n\"]{0,24})", r.text, re.I)
            return "breed", (m.group(1).strip() if m else "")
        title = re.search(r"<title>([^<]*)</title>", r.text, re.I)
        tl = (title.group(1).lower() if title else "")
        if any(k in tl for k in ("padavan", "asus", "rt-n56", "rt-n", "wive")):
            return "padavan", (title.group(1).strip() if title else "")
        # OpenWrt (Mi 3C): fresh boot serves LuCI at .1 (title 'LuCI'/'OpenWrt',
        # or the body links to /cgi-bin/luci). telnet 23 is closed, ssh 22 is open.
        if any(k in tl for k in ("openwrt", "luci")) or "/cgi-bin/luci" in r.text.lower():
            return "openwrt", (title.group(1).strip() if title else "OpenWrt")
    except Exception:
        pass
    # KeeneticOS? web may be blocked, but RCI or telnet reveals it.
    # Any 401 on /rci (or an X-NDM realm on /auth) means a Keenetic with a password.
    try:
        r = s.get(f"http://{LAN_IP}/rci/show/version", timeout=4)
        if r.status_code == 401:
            return "keenetic", (r.headers.get("X-NDM-Realm") or "rci-401")
        if r.status_code == 200 and re.search(r"ndm|sandbox|title|hw_id", r.text, re.I):
            return "keenetic", "open-rci"
    except Exception:
        pass
    try:
        r = s.get(f"http://{LAN_IP}/auth", timeout=4)
        if r.headers.get("X-NDM-Realm"):
            return "keenetic", r.headers.get("X-NDM-Realm", "")
    except Exception:
        pass
    # telnet open but nothing above -> could be keenetic (pw set) or a ghost
    if net.port_open(LAN_IP, 23, src_ip, 3):
        try:
            t = net.tcp_connect(LAN_IP, 23, src_ip, 6)
            t.settimeout(2.5)
            banner = t.recv(4096).decode("latin1", "replace")
            t.close()
            bl = banner.lower()
            if "keenetic" in bl or "(config)" in bl:
                return "keenetic", "telnet"
            if "login" in bl or "busybox" in bl:
                return "padavan", "telnet-login"
        except Exception:
            return "ghost", "telnet-no-banner"
    # OpenWrt answers ssh (dropbear) on 22 and runs no telnet - if 22 is open and
    # nothing above matched, it's an OpenWrt that didn't show its web title yet.
    if net.port_open(LAN_IP, 22, src_ip, 3):
        return "openwrt", "ssh-22"
    return None, ""


def detect(adapter, log=None):
    """Full detection. Reconfigures the PC's wired IP as it goes.
    Returns dict{state, ip, src_ip, model, supported, detail}."""
    out = {"state": "unknown", "ip": "", "src_ip": "", "model": "",
           "supported": False, "detail": "", "family": None}

    if log: log.step("probing for a stock Xiaomi (192.168.31.1) ...")
    net.set_static(adapter, STOCK_PC)
    net.wait_src_ready(STOCK_PC)
    st = _probe_stock(STOCK_PC)
    if st is None:
        st = _probe_stock(STOCK_PC)  # one retry after the stack settles
    if st is not None:
        model = (st["model"] or "").upper()
        out.update(state="stock", ip=STOCK_IP, src_ip=STOCK_PC, model=st["model"],
                   supported=any(k in model for k in KNOWN_MT7628),
                   family=family_of(model),
                   detail=f"rom {st['rom']} inited={st['inited']} bound={st['bound']}")
        if log: log.ok(f"STOCK Xiaomi: model={st['model']} rom={st['rom']}")
        return out

    if log: log.step("probing at 192.168.1.1 (Breed / KeeneticOS / Padavan) ...")
    net.set_static(adapter, LAN_PC)
    net.pin_host_route(adapter, LAN_IP)   # force .1 onto the cable (home gw is also .1)
    net.wait_src_ready(LAN_PC)
    mac = net.arp_mac(LAN_IP, adapter)
    # retry: the cable/ARP and a just-changed static IP are flaky for a few seconds
    kind, detail = None, ""
    import time as _t
    for _ in range(5):
        kind, detail = _probe_lan(LAN_PC)
        if kind:
            break
        _t.sleep(2)
    if kind:
        fam = family_of_breed_title(detail) if kind == "breed" else None
        out.update(state=kind, ip=LAN_IP, src_ip=LAN_PC, model=detail,
                   supported=True, family=fam, detail=f"mac {mac}; {detail}")
        if log: log.ok(f"{kind.upper()} detected ({detail}); device MAC {mac}")
        return out

    if log: log.err("nothing answered. Check cable/power; for Breed hold RESET while powering on.")
    out["detail"] = f"adapter {adapter}, device MAC {mac or 'none'}"
    return out
