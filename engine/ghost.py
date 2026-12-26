# Recovery helper for the "ghost" state: the OS rootfs was overwritten but the
# resident kernel + busybox ftpd are still alive, so there is no shell and no
# clean reboot (the hardware watchdog keeps being fed by the resident PID1).
#
# The main flows AVOID this state (we write Breed to the Bootloader partition and
# reboot normally). This is only a last-resort way to force a reboot into Breed
# when all you have left is FTP root-write.
#
# Trick: busybox ftpd can rename and store files but not chmod/symlink. The
# resident /tmp/ftpd is a symlink to the +x busybox. Rename it to /tmp/reboot
# (keeps the exec bit, still points at busybox -> the 'reboot' applet), store it
# into /proc/sys/kernel/hotplug, then fire a uevent -> kernel runs /tmp/reboot as
# root -> busybox reboot -> reboots.

import ftplib
import io


def ftp_hotplug_reboot(host="192.168.1.1", user="root", password="root", log=None):
    try:
        f = ftplib.FTP()
        f.connect(host, 21, timeout=10)
        f.login(user, password)
    except Exception as e:
        if log: log.err(f"ftp connect/login failed: {e}")
        return False
    try:
        # 1) make a reboot-named executable out of the resident ftpd symlink
        try:
            f.rename("/tmp/ftpd", "/tmp/reboot")
        except Exception:
            pass  # may already be done / named differently
        # 2) point the kernel hotplug helper at it
        f.storbinary("STOR /proc/sys/kernel/hotplug", io.BytesIO(b"/tmp/reboot\n"))
        # 3) fire a uevent so the kernel runs it as root
        f.storbinary("STOR /sys/class/mem/null/uevent", io.BytesIO(b"add\n"))
        if log: log.ok("hotplug reboot fired; device should drop and reboot into Breed")
        return True
    except Exception as e:
        # the connection usually dies as the box reboots - that's success, not failure
        if log: log.warn(f"ftp closed during reboot (expected): {e}")
        return True
    finally:
        try:
            f.quit()
        except Exception:
            pass
