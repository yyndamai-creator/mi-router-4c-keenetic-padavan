# Post-flash KeeneticOS configuration over the telnet CLI (robust: the web admin
# is often blocked on the cabled interface after the first web-wizard password).
# Bakes in every fix learned the hard way: single clean SSID, WPA2, WPS off,
# 802.11r / RRM / BSS-TM steering off, hostname, timezone, NTP, auto-update off.

import socket
import time
import re


def peek_banner(host, src_ip=None, t=4):
    """Open telnet, read the greeting WITHOUT logging in, close. Used to tell the
    real KeeneticOS login banner (has 'Login:') from the firstboot early CLI (a
    bare '(config)>' with no login, whose config does NOT persist). Answers telnet
    IAC so the device keeps talking. Returns '' if it can't connect."""
    try:
        s = socket.create_connection((host, 23), timeout=5,
                                     source_address=((src_ip, 0) if src_ip else None))
    except Exception:
        return ""
    buf = b""
    end = time.time() + t
    try:
        while time.time() < end:
            s.settimeout(0.8)
            try:
                d = s.recv(65536)
                if not d:
                    break
                out = b""; i = 0
                while i < len(d):
                    if d[i] == 255 and i + 2 < len(d):
                        c = d[i + 1]
                        out += bytes([255, 252 if c == 253 else 254, d[i + 2]])
                        i += 3; continue
                    buf += d[i:i + 1]; i += 1
                if out:
                    s.send(out)
                if b"ogin:" in buf or b">" in buf:
                    break
            except socket.timeout:
                if b"ogin:" in buf or b">" in buf:
                    break
    finally:
        try:
            s.close()
        except Exception:
            pass
    return re.sub(r"\x1b\[K|\x1b\[\d+D", "", buf.decode("latin1", "replace"))


class KeeneticCli:
    def __init__(self, host, admin_pass, src_ip=None, timeout=10, log=None,
                 passwords=None):
        self.log = log
        self.host = host
        self.src_ip = src_ip
        self.timeout = timeout
        # Candidate admin passwords to try. A re-flash of the SAME KeeneticOS keeps
        # the old config AND its admin password, so an empty password no longer logs
        # in and every config command is silently swallowed at the Login: prompt (no
        # error token -> no warning) and the unit keeps its old hostname/SSID. Try
        # the real passwords FIRST (empty last): a wrong first attempt can desync /
        # trip the anti-bruteforce delay, which is why an empty-first list failed on
        # a unit that actually had a password.
        cands = passwords if passwords is not None else [admin_pass or ""]
        cands = [("" if c is None else c) for c in cands]
        order = [c for c in cands if c]
        if "" in cands or not order:
            order.append("")
        seen = set()
        order = [c for c in order if not (c in seen or seen.add(c))] or [""]
        self.p = order[0]
        self.authed = False   # set True on a real login or a password-less open session
        self._login(order)

    def _open(self):
        s = socket.create_connection((self.host, 23), timeout=self.timeout,
                                     source_address=((self.src_ip, 0) if self.src_ip else None))
        s.settimeout(1.2)
        return s

    def _read_until(self, tokens, t):
        """Read (answering telnet IAC via _read) until any token appears or t secs."""
        end = time.time() + t
        buf = ""
        while time.time() < end:
            buf += self._read(0.6)
            if any(tok in buf for tok in tokens):
                break
        return buf

    def _login(self, order):
        """Log in, trying each candidate password on its OWN fresh connection (so a
        wrong attempt can't desync the next one). Keeps the first session that gets
        to a '>' prompt."""
        last = ""
        for pw in order:
            self.s = self._open()
            banner = self._read_until(("ogin:", ">"), 4)
            last = banner
            low = banner.lower()
            if ">" in banner and "ogin:" not in low:
                self.p = pw                      # no login required (fresh unit)
                self.authed = True
                if self.log:
                    self.log.info("CLI: open session (no login prompt)")
                return
            self.send("admin")
            self._read_until(("assword:", ">"), 3)
            self.send(pw)
            out = self._read(2.5)
            last = out
            low = out.lower()
            if ">" in out and "incorrect" not in low and "fail" not in low and \
                    not low.rstrip().endswith("login:"):
                self.p = pw
                self.authed = True
                if self.log:
                    self.log.ok("CLI logged in (" +
                                ("no password" if pw == "" else "password OK") + ")")
                return
            try:
                self.s.close()
            except Exception:
                pass
        # none worked: keep one open session so apply() still runs (harmlessly), but
        # warn loudly and show what the device said, so the log is diagnostic.
        self.s = self._open()
        self._read(2)
        self.p = order[0]
        if self.log:
            snip = " ".join(last.split())[:70]
            self.log.warn("CLI login FAILED with the known passwords - the new "
                          "settings will NOT apply. Type the unit's CURRENT admin "
                          "password in the 'Stock router password' field and retry. "
                          f"[device said: {snip}]")

    def _read(self, t):
        self.s.settimeout(t)
        buf = b""; end = time.time() + t
        while time.time() < end:
            try:
                d = self.s.recv(65536)
                if not d:
                    break
                out = b""; i = 0
                while i < len(d):
                    if d[i] == 255 and i + 2 < len(d):
                        c = d[i + 1]
                        out += bytes([255, 252 if c == 253 else 254, d[i + 2]])
                        i += 3; continue
                    buf += d[i:i + 1]; i += 1
                if out:
                    self.s.send(out)
            except socket.timeout:
                pass
        return re.sub(r"\x1b\[K|\x1b\[\d+D", "", buf.decode("latin1", "replace"))

    def send(self, line):
        self.s.send(line.encode() + b"\r\n")

    def run(self, cmd, wait=1.0, optional=False):
        self.send(cmd)
        out = self._read(wait)
        masked = cmd.replace(self.p, "***") if self.p else cmd
        low = out.lower()
        if self.log and ("error" in low or "no such command" in low or "invalid" in low) and not optional:
            tail = out.strip().splitlines()[-1][:80] if out.strip() else "?"
            self.log.warn(f"({masked}): {tail}")
        return out

    def _set_security(self, wifi_pass, security):
        # security: "wpa2" (default, widest compatibility), "wpa2wpa3" (mixed),
        # "wpa3" (modern only - locks out old clients).
        self.run(f"authentication wpa-psk {wifi_pass}")
        self.run("encryption enable")
        if security == "wpa3":
            self.run("encryption wpa3")
            self.run("no encryption wpa2", optional=True)
        elif security == "wpa2wpa3":
            self.run("encryption wpa2")
            self.run("encryption wpa3", optional=True)
        else:  # wpa2
            self.run("encryption wpa2")
            self.run("no encryption wpa3", optional=True)

    def apply(self, ssid, wifi_pass, hostname, mode="router", channel="1",
              wps_off=True, ft_rrm_off=True, timezone="Asia/Ashgabat",
              ntp=("pool.ntp.org", "1.pool.ntp.org"), admin_pass=None,
              uplink="wired", uplink_ssid=None, uplink_pass=None,
              security="wpa2"):
        L = self.log
        if L: L.step("leaving factory mode + setting device mode")
        self.run("eula accept", optional=True)
        if mode == "ap":
            self.run("system mode extender", 1.5, optional=True)
        else:
            self.run("system mode router", 1.5, optional=True)

        if L: L.step("hostname, timezone, NTP, auto-update off")
        self.run(f"system hostname {hostname}")
        self.run(f"system clock timezone {timezone}")
        for srv in ntp:
            self.run(f"ntp server {srv}", optional=True)
        self.run("components auto-update disable", optional=True)

        if L: L.step(f"radio channel {channel}")
        self.run("interface WifiMaster0", optional=True)
        self.run(f"channel {channel}", optional=True)
        self.run("exit", optional=True)

        if L: L.step(f"one clean Wi-Fi: SSID + {security.upper()}, WPS/FT/RRM off")
        self.run("interface WifiMaster0/AccessPoint0")
        self.run(f"ssid {ssid}")
        self._set_security(wifi_pass, security)
        if ft_rrm_off:
            self.run("no ft enable", optional=True)
            self.run("no rrm", optional=True)
        if wps_off:
            self.run("no wps", optional=True)
        self.run("up")
        self.run("exit")

        # align the mesh WLAN (newer FW) to the same SSID + kill KeeneticNANO/steering
        m = self.run("mws wlan DEFAULT__", optional=True)
        if "no such command" not in m.lower():
            self.run(f"ssid name {ssid}", optional=True)
            if security == "wpa3":
                self.run("encryption wpa3", optional=True)
            elif security == "wpa2wpa3":
                self.run("encryption wpa2", optional=True)
                self.run("encryption wpa3", optional=True)
            else:
                self.run("encryption wpa2", optional=True)
            self.run(f"wpa psk {wifi_pass}", optional=True)
            if ft_rrm_off:
                self.run("no ft enable", optional=True)
                self.run("no rrm enable", optional=True)
            if wps_off:
                self.run("no wps enable", optional=True)
            self.run("exit", optional=True)

        if L: L.step("uplink")
        self.run("interface WifiMaster0/AccessPoint1", optional=True)
        self.run("down", optional=True)
        self.run("exit", optional=True)
        self.run("interface WifiMaster0/WifiStation0", optional=True)
        if uplink == "wireless" and uplink_ssid:
            self.run(f"ssid {uplink_ssid}", optional=True)
            self.run(f"authentication wpa-psk {uplink_pass}", optional=True)
            self.run("encryption enable", optional=True)
            self.run("encryption wpa2", optional=True)
            self.run("up", optional=True)
        else:
            self.run("no wps", optional=True)
            self.run("down", optional=True)
        self.run("exit", optional=True)

        if admin_pass:
            if L: L.step("admin password")
            self.run(f"user admin password plain {admin_pass}")

        if L: L.step("saving configuration")
        self.run("system configuration save", 2.5)
        if L: L.ok("configuration applied and saved")

    def read_wifi(self):
        """Read back the applied SSID + hostname. Uses a scoped 'show interface'
        for the SSID (small output) and falls back to the running-config - the
        full running-config can be long enough to truncate inside the read
        window, which left both blank on a live unit after a good flash."""
        ssid = ""
        ap = self.run("show interface WifiMaster0/AccessPoint0", 3.5, optional=True)
        m = re.search(r'ssid\s*[:=]?\s*"?([^"\r\n]+?)"?\s*$', ap, re.I | re.M)
        if m:
            ssid = m.group(1).strip()
        # running-config for the hostname (and SSID fallback). Read long; a big
        # config can take several seconds to stream over telnet.
        rc = self.run("show running-config", 9, optional=True)
        host = ""
        hm = re.search(r'(?:^|\s)hostname\s+"?([^"\r\n]+?)"?\s*$', rc, re.I | re.M)
        if hm:
            host = hm.group(1).strip()
        if not ssid:
            sm = re.search(r'(?:^|\s)ssid\s+"?([^"\r\n]+?)"?\s*$', rc, re.I | re.M)
            if sm:
                ssid = sm.group(1).strip()
        return {"hostname": host, "ssid": ssid, "raw": ap + "\n---\n" + rc}

    def close(self):
        try:
            self.s.close()
        except Exception:
            pass
