# Networking backbone: source-IP-bound HTTP + raw sockets, Windows adapter control.
#
# Every router on this project answers at 192.168.1.1 (Breed/Keenetic) or
# 192.168.31.1 (stock Xiaomi) - and the home gateway is usually ALSO 192.168.1.1.
# So we never trust the default route: we bind the source address to the PC's
# wired IP and, when needed, pin a /32 host route onto the cabled adapter.

import os
import socket
import subprocess
import ctypes
import time

import requests
from requests.adapters import HTTPAdapter

try:
    from urllib3.poolmanager import PoolManager
except Exception:  # pragma: no cover - older requests vendoring
    from requests.packages.urllib3.poolmanager import PoolManager


# ----- Windows privilege / shell helpers ------------------------------------

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def _run(args, timeout=25):
    """Run a Windows command, never opening a console window. Returns (rc, out)."""
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                           startupinfo=si)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 1, "timeout"
    except Exception as e:
        return 1, str(e)


def _ps(script, timeout=25):
    return _run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], timeout)


# ----- Adapter enumeration & configuration ----------------------------------

def list_wired_adapters():
    """Return [{'name', 'status', 'mac', 'ipv4'}] for physical Ethernet adapters."""
    rc, out = _ps(
        "Get-NetAdapter -Physical | Where-Object { $_.MediaType -eq '802.3' -or "
        "$_.Name -like '*Ethernet*' } | ForEach-Object { "
        "$ip=(Get-NetIPAddress -InterfaceIndex $_.ifIndex -AddressFamily IPv4 "
        "-ErrorAction SilentlyContinue | Select-Object -First 1).IPAddress; "
        "'{0}|{1}|{2}|{3}' -f $_.Name,$_.Status,$_.MacAddress,$ip }")
    res = []
    for line in out.splitlines():
        line = line.strip()
        if not line or "|" not in line:
            continue
        parts = (line.split("|") + ["", "", "", ""])[:4]
        res.append({"name": parts[0], "status": parts[1],
                    "mac": parts[2], "ipv4": parts[3]})
    return res


def list_all_adapters():
    """Return [{'name','status','mac','ipv4','kind'}] for EVERY physical adapter
    (wired + Wi-Fi), so the NIC test can tell the user whether the router is seen
    on a cable or only over Wi-Fi. kind is 'wired' | 'wifi' | 'other'."""
    rc, out = _ps(
        "Get-NetAdapter -Physical | ForEach-Object { "
        "$ip=(Get-NetIPAddress -InterfaceIndex $_.ifIndex -AddressFamily IPv4 "
        "-ErrorAction SilentlyContinue | Select-Object -First 1).IPAddress; "
        "'{0}|{1}|{2}|{3}|{4}|{5}' -f $_.Name,$_.Status,$_.MacAddress,$ip,"
        "$_.MediaType,$_.PhysicalMediaType }")
    res = []
    for line in out.splitlines():
        line = line.strip()
        if not line or "|" not in line:
            continue
        parts = (line.split("|") + [""] * 6)[:6]
        name, status, mac, ipv4, media, phys = parts
        blob = f"{name} {media} {phys}".lower()
        if "802.11" in blob or "wireless" in blob or "wi-fi" in blob or "wifi" in blob:
            kind = "wifi"
        elif media == "802.3" or "ethernet" in name.lower():
            kind = "wired"
        else:
            kind = "other"
        res.append({"name": name, "status": status, "mac": mac,
                    "ipv4": ipv4, "kind": kind})
    return res


# Router IPs this tool ever talks to: Breed/KeeneticOS/Padavan at .1.1, the stock
# Xiaomi at .31.1. The NIC test probes these from each adapter's own source IP.
ROUTER_IPS = ("192.168.1.1", "192.168.31.1")


def adapter_reaches_router(src_ipv4, router_ips=ROUTER_IPS,
                           ports=(80, 443, 23, 22), timeout=1.2):
    """From a given local source IP, try a TCP connect to each router IP/port.
    Returns (True, router_ip) on the first success, else (False, None). Only
    meaningful when the adapter already holds an IP in the router's subnet."""
    if not src_ipv4:
        return False, None
    for rip in router_ips:
        for port in ports:
            if port_open(rip, port, src_ipv4, timeout):
                return True, rip
    return False, None


def set_static(adapter, ip, mask="255.255.255.0"):
    """Give the cabled adapter a static IP with NO gateway (so the Wi-Fi default
    route - hence internet - is left intact). Admin required."""
    rc, out = _run(["netsh", "interface", "ip", "set", "address",
                    f"name={adapter}", "static", ip, mask])
    # ignoredefaultroutes keeps any later DHCP from stealing the default route
    _ps(f"Set-NetIPInterface -InterfaceAlias '{adapter}' -AddressFamily IPv4 "
        f"-IgnoreDefaultRoutes Enabled -ErrorAction SilentlyContinue")
    # Windows briefly drops the address while it re-applies, so a socket bound to
    # the new IP right after can fail (WinError 10049). Wait until it's bindable.
    wait_src_ready(ip)
    return rc == 0, out


def set_dhcp(adapter):
    """Return the adapter to DHCP and normal routing (restores internet)."""
    _ps(f"Set-NetIPInterface -InterfaceAlias '{adapter}' -AddressFamily IPv4 "
        f"-IgnoreDefaultRoutes Disabled -ErrorAction SilentlyContinue")
    rc, out = _run(["netsh", "interface", "ip", "set", "address",
                    f"name={adapter}", "dhcp"])
    _run(["netsh", "interface", "ip", "set", "dns", f"name={adapter}", "dhcp"])
    return rc == 0, out


def pin_host_route(adapter, dest_ip):
    """Force traffic to dest_ip onto the cabled adapter (on-link /32). Needed to
    reach a router whose IP (192.168.1.1) collides with the home gateway.
    NOTE: this briefly drops internet if the Wi-Fi default gateway is the same IP."""
    _ps(f"Remove-NetRoute -DestinationPrefix '{dest_ip}/32' -Confirm:$false "
        f"-ErrorAction SilentlyContinue")
    rc, out = _ps(
        f"$i=(Get-NetAdapter -Name '{adapter}').ifIndex; "
        f"New-NetRoute -DestinationPrefix '{dest_ip}/32' -InterfaceIndex $i "
        f"-NextHop 0.0.0.0 -RouteMetric 1 -ErrorAction Stop")
    return rc == 0, out


def unpin_host_route(dest_ip):
    _ps(f"Remove-NetRoute -DestinationPrefix '{dest_ip}/32' -Confirm:$false "
        f"-ErrorAction SilentlyContinue")


# ----- Windows Firewall (temporary inbound allow) ---------------------------

def fw_open_port(port, log=None):
    """Open a temporary inbound rule so the router can connect BACK to our file
    server. The cable network is usually 'Public', where Windows blocks inbound by
    default - without this the router can't fetch busybox and telnet never comes up.
    Adds BOTH a port rule and a program rule (the latter overrides any stale
    per-app block left by a 'Cancel' on an earlier firewall prompt). Admin needed
    (the app runs elevated). Returns the base rule name for fw_close_port."""
    import sys
    name = f"XiaomiFlashStudio-inbound-{port}"
    _run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"])
    rc1, o1 = _run(["netsh", "advfirewall", "firewall", "add", "rule",
                    f"name={name}", "dir=in", "action=allow", "protocol=TCP",
                    f"localport={port}", "profile=any"])
    exe = sys.executable or ""
    pname = name + "-prog"
    rc2 = None
    if exe and exe.lower().endswith(".exe"):
        _run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={pname}"])
        rc2, _ = _run(["netsh", "advfirewall", "firewall", "add", "rule",
                       f"name={pname}", "dir=in", "action=allow", "enable=yes",
                       f"program={exe}", "profile=any"])
    if log:
        ok = (rc1 == 0)
        if ok:
            log.info(f"firewall: inbound allowed on port {port}"
                     + (" + program rule" if rc2 == 0 else ""))
        else:
            log.warn(f"firewall rule may not have applied (netsh rc={rc1}); "
                     f"if telnet fails, allow XiaomiFlashStudio manually. {o1.strip()[:120]}")
    return name


def fw_close_port(name):
    if name:
        _run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"])
        _run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}-prog"])


def arp_mac(dest_ip, adapter=None):
    """Resolve the L2 MAC of dest_ip on the cabled adapter (confirms WHICH device
    answers - home gateway vs the router)."""
    scope = f"-InterfaceAlias '{adapter}'" if adapter else ""
    _ps(f"Test-Connection -ComputerName {dest_ip} -Count 1 -IPv4 "
        f"-TimeoutSeconds 2 -ErrorAction SilentlyContinue | Out-Null")
    rc, out = _ps(f"(Get-NetNeighbor -IPAddress {dest_ip} {scope} "
                  f"-ErrorAction SilentlyContinue | Select-Object -First 1)"
                  f".LinkLayerAddress")
    mac = out.strip().splitlines()[0].strip() if out.strip() else ""
    return mac


# ----- Source-bound HTTP -----------------------------------------------------

class _SrcAdapter(HTTPAdapter):
    def __init__(self, src_ip, *a, **k):
        self._src = src_ip
        super().__init__(*a, **k)

    def init_poolmanager(self, connections, maxsize, block=False, **kw):
        self.poolmanager = PoolManager(
            num_pools=connections, maxsize=maxsize, block=block,
            source_address=(self._src, 0), **kw)


def http_session(src_ip=None):
    s = requests.Session()
    if src_ip:
        s.mount("http://", _SrcAdapter(src_ip))
        s.mount("https://", _SrcAdapter(src_ip))
    s.trust_env = False  # ignore any system proxy
    return s


def wait_http(url, src_ip=None, tries=30, delay=2, timeout=4, want=(200,)):
    """Poll an HTTP endpoint until it answers with a wanted status. Returns the
    response or None. Retries hard through the ARP/cable flakiness we hit."""
    s = http_session(src_ip)
    for _ in range(tries):
        try:
            r = s.get(url, timeout=timeout)
            if r.status_code in want:
                return r
        except Exception:
            pass
        time.sleep(delay)
    return None


# ----- Raw sockets (source-bound) -------------------------------------------

def tcp_connect(host, port, src_ip=None, timeout=8):
    src = (src_ip, 0) if src_ip else None
    return socket.create_connection((host, port), timeout=timeout, source_address=src)


def port_open(host, port, src_ip=None, timeout=3):
    try:
        s = tcp_connect(host, port, src_ip, timeout)
        s.close()
        return True
    except Exception:
        return False


def wait_src_ready(src_ip, tries=12, delay=1.0):
    """After changing a static IP, the stack needs a moment (DAD) before the new
    source address is usable. Poll until a socket can bind to it."""
    for _ in range(tries):
        try:
            s = socket.socket()
            s.bind((src_ip, 0))
            s.close()
            return True
        except Exception:
            time.sleep(delay)
    return False
