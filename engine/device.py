# Detect what firmware the cabled router is currently running, and identify the
# model. Sets the PC's wired IP to the right subnet for each probe and never
# trusts the default route (home gateway is often 192.168.1.1 too).

import re

from . import net

# MT7628-class Xiaomi boards this toolkit's Breed + images are proven on.
KNOWN_MT7628 = {"R4CM", "R4AC", "R4A", "R4AV2", "RA50", "R4C"}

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
    return None, ""


def detect(adapter, log=None):
    """Full detection. Reconfigures the PC's wired IP as it goes.
    Returns dict{state, ip, src_ip, model, supported, detail}."""
    out = {"state": "unknown", "ip": "", "src_ip": "", "model": "",
           "supported": False, "detail": ""}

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
        out.update(state=kind, ip=LAN_IP, src_ip=LAN_PC, model=detail,
                   supported=True, detail=f"mac {mac}; {detail}")
        if log: log.ok(f"{kind.upper()} detected ({detail}); device MAC {mac}")
        return out

    if log: log.err("nothing answered. Check cable/power; for Breed hold RESET while powering on.")
    out["detail"] = f"adapter {adapter}, device MAC {mac or 'none'}"
    return out
