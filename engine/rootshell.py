# Root telnet shell on a rooted stock unit (after the exploit) or on the ghost.
# Handles IAC negotiation, file push/pull over the staged busybox nc, mtd read/write.

import socket
import time
import re

from . import net


class RootTelnet:
    def __init__(self, host, src_ip=None, timeout=10, log=None):
        self.host = host
        self.src = src_ip
        self.log = log
        self.s = net.tcp_connect(host, 23, src_ip, timeout)
        self.s.settimeout(1.2)
        banner = self._read(3)
        low = banner.lower()
        if "ogin" in low:
            self.send("root"); self._read(1.5)
            self.send("root"); self._read(2.5)
        elif "assword" in low:
            self.send("root"); self._read(2.5)

    def _read(self, t):
        self.s.settimeout(t)
        buf = b""
        end = time.time() + t
        while time.time() < end:
            try:
                d = self.s.recv(65536)
                if not d:
                    break
                out = b""; i = 0
                while i < len(d):
                    if d[i] == 255 and i + 2 < len(d):           # telnet IAC
                        c = d[i + 1]
                        out += bytes([255, 254 if c in (251, 252) else 252, d[i + 2]])
                        i += 3; continue
                    buf += d[i:i + 1]; i += 1
                if out:
                    self.s.send(out)
            except socket.timeout:
                pass
        return re.sub(r"\x1b\[K|\x1b\[\d+D", "", buf.decode("latin1", "replace"))

    def send(self, line):
        self.s.send(line.encode() + b"\r\n")

    def run(self, cmd, wait=2.0):
        self.send(cmd)
        return self._read(wait)

    def md5(self, remote_path, wait=8):
        out = self.run(f"md5sum {remote_path}", wait)
        m = re.search(r"\b([0-9a-f]{32})\b", out)
        return m.group(1) if m else None

    def proc_mtd(self):
        """Return {name: (dev, size, erasesize)} from /proc/mtd."""
        out = self.run("cat /proc/mtd", 3)
        table = {}
        for line in out.splitlines():
            m = re.match(r"(mtd\d+):\s+([0-9a-fA-F]+)\s+([0-9a-fA-F]+)\s+\"([^\"]+)\"", line.strip())
            if m:
                table[m.group(4)] = (m.group(1), int(m.group(2), 16), int(m.group(3), 16))
        return table

    # ----- file transfer over the staged busybox nc -------------------------

    def push_file(self, local_path, remote_path, port=9204, verify=True):
        """Send a local file to the router via a one-shot busybox nc listener.

        The listener has to run in the background with its stdin nailed to
        /dev/null, not just left on the telnet terminal: busybox nc only lets
        go of the shell once BOTH the socket and stdin have seen EOF, and the
        telnet terminal never sends one. Left foregrounded, nc never returns
        the prompt - the next command we type (the md5sum check) is swallowed
        by the still-running nc instead of reaching a shell, and comes back
        as nothing (the classic "remote=None" symptom)."""
        data = open(local_path, "rb").read()
        marker = f"PUSHDONE{port}"
        self.run(
            f"rm -f {remote_path}; "
            f"(/tmp/busybox nc -l -p {port} >{remote_path} </dev/null; echo {marker}) &",
            1.0,
        )
        time.sleep(1.0)
        c = net.tcp_connect(self.host, port, self.src, 20)
        c.sendall(data)
        c.shutdown(socket.SHUT_WR)
        c.close()
        # wait for the background job's own "done" echo instead of guessing a
        # sleep - a bigger image just needs a few more read cycles, not a
        # bigger fixed nap.
        out = self._read(1.0)
        deadline = time.time() + max(15, len(data) / 200000)
        while marker not in out and time.time() < deadline:
            out += self._read(1.0)
        if verify:
            import hashlib
            # integrity check only: compare against the router's busybox md5sum
            local_md5 = hashlib.md5(data, usedforsecurity=False).hexdigest()
            remote_md5 = self.md5(remote_path)
            ok = (remote_md5 == local_md5)
            if self.log:
                (self.log.ok if ok else self.log.err)(
                    f"push {remote_path}: local={local_md5} remote={remote_md5} "
                    f"{'MATCH' if ok else 'MISMATCH'}")
            return ok
        return True

    def pull_mtd(self, dev, local_out, nbytes, port=9205, timeout=900):
        """Stream a raw flash region (e.g. /dev/mtd0) straight to the PC - no
        router-side storage needed. Returns bytes written."""
        srv = socket.socket()
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        bind_ip = self.src or "0.0.0.0"
        srv.bind((bind_ip, port))
        srv.listen(1)
        srv.settimeout(30)
        pc_ip = bind_ip
        bs = 65536
        count = (nbytes + bs - 1) // bs
        self.run(f"dd if={dev} bs={bs} count={count} 2>/dev/null | "
                 f"/tmp/busybox nc {pc_ip} {port}", 1.0)
        got = 0
        try:
            c, _ = srv.accept()
            c.settimeout(timeout)
            with open(local_out, "wb") as f:
                while got < nbytes:
                    try:
                        d = c.recv(65536)
                    except socket.timeout:
                        break
                    if not d:
                        break
                    f.write(d); got += len(d)
            c.close()
        finally:
            srv.close()
        return got

    def mtd_write(self, remote_path, partition):
        """Write an image into a named mtd partition WITHOUT the reboot flag."""
        out = self.run(f"mtd write {remote_path} {partition}", 25)
        return out

    def reboot(self):
        self.run("reboot", 2)

    def close(self):
        try:
            self.s.close()
        except Exception:
            pass
