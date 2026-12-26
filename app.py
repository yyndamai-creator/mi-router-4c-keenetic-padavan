#!/usr/bin/env python3
# Xiaomi Flash Studio - GUI wizard (EN/RU/TR) to convert Xiaomi MT7628 routers
# (4C / 4A-100M / R4AC) between stock, KeeneticOS 5.2.2 and Padavan.
# Modern flat UI built on tk primitives (full colour control) + a few ttk widgets.

import os
import sys
import ctypes
import queue
import threading
import webbrowser

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from engine import net, assets, device as dev, flows, firmware as fw
from engine.log import Logger
from engine import i18n

APP = "Xiaomi Flash Studio"
VERSION = "1.1.2"

# ----- palette ---------------------------------------------------------------
C_CANVAS = "#eef2f0"
C_CARD = "#ffffff"
C_BORDER = "#d4ddd8"
C_INK = "#16211d"
C_MUT = "#5a6b64"
C_ACCENT = "#0f7a5a"
C_ACCENT_D = "#0b5c43"
C_HEAD = "#0b3b2e"
C_DANGER = "#a8101a"
C_FIELD = "#f3f6f4"
FONT = "Segoe UI"

STATE_COLORS = {
    "stock": "#9a6a00", "breed": "#59a7ff", "keenetic": C_ACCENT,
    "padavan": "#7a4fd0", "ghost": C_DANGER, "unknown": C_MUT,
}

HOME_OUT = os.path.join(os.path.expanduser("~"), "XiaomiFlashStudio")
OUT_DIR = os.path.join(HOME_OUT, "output")
LOG_DIR = os.path.join(HOME_OUT, "logs")


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def relaunch_as_admin():
    try:
        params = " ".join(f'"{a}"' for a in sys.argv)
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
    except Exception:
        pass
    sys.exit(0)


class App:
    def __init__(self, root, lang="en"):
        self.root = root
        self.lang = lang
        self.q = queue.Queue()
        self.tx = []            # [(widget, key)] for live retranslation
        self.busy = False
        self.state = None
        os.makedirs(OUT_DIR, exist_ok=True)
        self.log = Logger(LOG_DIR)
        self.log.set_sink(lambda lvl, txt: self.q.put((lvl, txt)))
        self._build()
        self.root.after(120, self._drain)
        self.retranslate()
        self.log.info(f"{APP} {VERSION} ready. Output: {OUT_DIR}")
        self._refresh_adapters()
        self._autofill_firmware()

    def t(self, key):
        return i18n.tr(self.lang, key)

    # ---------------------------------------------------------------- styling
    def _style(self):
        st = ttk.Style()
        try:
            st.theme_use("clam")
        except Exception:
            pass
        st.configure("TCombobox", fieldbackground=C_FIELD, background=C_CARD,
                     bordercolor=C_BORDER, arrowcolor=C_INK, padding=4)
        st.configure("Flat.Horizontal.TProgressbar", background=C_ACCENT,
                     troughcolor=C_FIELD, bordercolor=C_BORDER)

    def _card(self, parent, key):
        """A white rounded-ish card with a bold title label."""
        wrap = tk.Frame(parent, bg=C_CANVAS)
        wrap.pack(fill="x", padx=16, pady=(0, 10))
        card = tk.Frame(wrap, bg=C_CARD, highlightbackground=C_BORDER,
                        highlightthickness=1, bd=0)
        card.pack(fill="x")
        title = tk.Label(card, bg=C_CARD, fg=C_INK, anchor="w",
                         font=(FONT, 11, "bold"))
        title.pack(fill="x", padx=14, pady=(10, 2))
        self.tx.append((title, key))
        body = tk.Frame(card, bg=C_CARD)
        body.pack(fill="x", padx=14, pady=(0, 12))
        return body

    def _btn(self, parent, key, cmd, kind="secondary", width=None):
        if kind == "accent":
            bg, fg, abg = C_ACCENT, "#ffffff", C_ACCENT_D
        elif kind == "ghost":
            bg, fg, abg = C_CARD, C_ACCENT, "#e7f3ee"
        else:
            bg, fg, abg = "#e9efec", C_INK, "#dde7e2"
        b = tk.Button(parent, command=cmd, bg=bg, fg=fg, activebackground=abg,
                      activeforeground=fg, relief="flat", bd=0, cursor="hand2",
                      font=(FONT, 10, "bold" if kind == "accent" else "normal"),
                      padx=14, pady=7, highlightthickness=0)
        if width:
            b.config(width=width)
        self.tx.append((b, key))
        return b

    def _lbl(self, parent, key=None, text=None, **kw):
        opts = dict(bg=kw.pop("bg", C_CARD), fg=kw.pop("fg", C_INK),
                    font=kw.pop("font", (FONT, 10)), anchor=kw.pop("anchor", "w"))
        lab = tk.Label(parent, text=text or "", **opts, **kw)
        if key:
            self.tx.append((lab, key))
        return lab

    # ---------------------------------------------------------------- layout
    def _build(self):
        self.root.title(f"{APP} {VERSION}")
        self.root.geometry("1000x820")
        self.root.minsize(920, 720)
        self.root.configure(bg=C_CANVAS)
        self._style()

        # header band
        head = tk.Frame(self.root, bg=C_HEAD)
        head.pack(fill="x")
        inner = tk.Frame(head, bg=C_HEAD); inner.pack(fill="x", padx=18, pady=12)
        tk.Label(inner, text=APP, bg=C_HEAD, fg="#ffffff",
                 font=(FONT, 17, "bold")).pack(side="left")
        tk.Label(inner, text=f"v{VERSION}", bg=C_HEAD, fg="#8fc9b4",
                 font=(FONT, 10)).pack(side="left", padx=(8, 0), pady=(6, 0))
        # language selector (right)
        self.cmb_lang = ttk.Combobox(inner, state="readonly", width=10,
                                     values=[i18n.LANG_NAMES[l] for l in i18n.LANGS])
        self.cmb_lang.current(i18n.LANGS.index(self.lang))
        self.cmb_lang.pack(side="right")
        self.cmb_lang.bind("<<ComboboxSelected>>", self._on_lang)
        self.lbl_lang = tk.Label(inner, bg=C_HEAD, fg="#8fc9b4", font=(FONT, 10))
        self.lbl_lang.pack(side="right", padx=(0, 8))
        self.tx.append((self.lbl_lang, "language"))
        self.lbl_sub = tk.Label(head, bg=C_HEAD, fg="#bfe0d4", font=(FONT, 9),
                                anchor="w")
        self.lbl_sub.pack(fill="x", padx=18, pady=(0, 10))
        self.tx.append((self.lbl_sub, "subtitle"))

        # body = scrollable cards (top, expand) + fixed log + fixed action bar (bottom)
        body = tk.Frame(self.root, bg=C_CANVAS)
        body.pack(fill="both", expand=True)

        # --- action bar pinned to the very bottom (START / info / help ALWAYS visible)
        bar = tk.Frame(body, bg=C_CARD, highlightbackground=C_BORDER, highlightthickness=1)
        bar.pack(side="bottom", fill="x")
        barin = tk.Frame(bar, bg=C_CARD); barin.pack(fill="x", padx=16, pady=10)
        self.btn_start = self._btn(barin, "start", self._on_start, kind="accent", width=16)
        self.btn_start.pack(side="left")
        self._btn(barin, "finish", self._on_finish).pack(side="left", padx=6)
        self._btn(barin, "open_out", lambda: os.startfile(OUT_DIR)).pack(side="left")
        self._btn(barin, "info", self._guide, kind="ghost").pack(side="left", padx=6)
        self._btn(barin, "help", self._help, kind="ghost").pack(side="left")
        self.prog = ttk.Progressbar(barin, mode="indeterminate", length=160,
                                    style="Flat.Horizontal.TProgressbar")
        self.prog.pack(side="right", pady=4)

        # --- log pinned just above the action bar (fixed, modest height)
        logwrap = tk.Frame(body, bg=C_CANVAS)
        logwrap.pack(side="bottom", fill="x", padx=16, pady=(2, 8))
        self.lbl_log = self._lbl(logwrap, "log", bg=C_CANVAS, fg=C_MUT,
                                 font=(FONT, 10, "bold"))
        self.lbl_log.pack(anchor="w", pady=(0, 4))
        logbox = tk.Frame(logwrap, bg="#0e1512", highlightbackground=C_BORDER,
                          highlightthickness=1)
        logbox.pack(fill="x")
        self.txt = tk.Text(logbox, wrap="word", bg="#0e1512", fg="#d7e6df", height=7,
                           insertbackground="#d7e6df", relief="flat", bd=0,
                           font=("Consolas", 10), padx=10, pady=8)
        self.txt.pack(side="left", fill="both", expand=True)
        lsb = ttk.Scrollbar(logbox, command=self.txt.yview); lsb.pack(side="right", fill="y")
        self.txt.config(yscrollcommand=lsb.set)
        for lvl, col in [("INFO", "#9fb4ab"), ("OK", "#39d98a"), ("WARN", "#f5c542"),
                         ("ERR", "#ff6b6b"), ("STEP", "#6fb4ff")]:
            self.txt.tag_config(lvl, foreground=col)

        # --- scrollable card area fills the rest
        scrollwrap = tk.Frame(body, bg=C_CANVAS)
        scrollwrap.pack(side="top", fill="both", expand=True)
        cv = tk.Canvas(scrollwrap, bg=C_CANVAS, highlightthickness=0)
        csb = ttk.Scrollbar(scrollwrap, command=cv.yview); csb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)
        cv.config(yscrollcommand=csb.set)
        top = tk.Frame(cv, bg=C_CANVAS)
        tcid = cv.create_window((0, 0), window=top, anchor="nw")
        top.bind("<Configure>", lambda e: cv.config(scrollregion=cv.bbox("all")))
        cv.bind("<Configure>", lambda e: cv.itemconfig(tcid, width=e.width))
        self._wheel(cv)
        tk.Frame(top, bg=C_CANVAS, height=12).pack(fill="x")  # top breathing room

        # --- adapter card
        c = self._card(top, "sec_adapter")
        self.cmb_adapter = ttk.Combobox(c, state="readonly", width=46)
        self.cmb_adapter.pack(side="left", pady=2)
        self._btn(c, "refresh", self._refresh_adapters).pack(side="left", padx=6)
        self._btn(c, "detect", self._on_detect, kind="accent").pack(side="left")
        self.chip = tk.Label(c, text="", bg=C_MUT, fg="#fff", font=(FONT, 9, "bold"),
                             padx=10, pady=3)
        self.chip.pack(side="right")
        self.lbl_state = self._lbl(c, text="")
        self.lbl_state.pack(side="right", padx=10)

        # --- target card
        c = self._card(top, "sec_target")
        self.target = tk.StringVar(value="keenetic")
        grid = tk.Frame(c, bg=C_CARD); grid.pack(fill="x")
        opts = [("keenetic", "t_keenetic"), ("padavan", "t_padavan"),
                ("rollback", "t_rollback"), ("configure", "t_configure"),
                ("backup", "t_backup"), ("breed", "t_breed")]
        for i, (val, key) in enumerate(opts):
            rb = tk.Radiobutton(grid, value=val, variable=self.target, bg=C_CARD,
                                fg=C_INK, activebackground=C_CARD, selectcolor=C_CARD,
                                font=(FONT, 10), anchor="w", highlightthickness=0, bd=0)
            rb.grid(row=i // 2, column=i % 2, sticky="w", padx=4, pady=3)
            self.tx.append((rb, key))

        # --- firmware card
        c = self._card(top, "sec_fw")
        self.p_base = self._filerow(c, "fw_base", assets.check_keenetic_base)
        self.p_env = self._filerow(c, "fw_env", assets.check_env_template)
        self.p_pad = self._filerow(c, "fw_pad", assets.check_padavan)
        self.p_backup = self._filerow(c, "fw_backup", assets.check_full_image)
        fwbar = tk.Frame(c, bg=C_CARD); fwbar.pack(fill="x", pady=(6, 0))
        self.lbl_fw = self._lbl(fwbar, text="", fg=C_MUT, font=(FONT, 9))
        self.lbl_fw.pack(side="left")
        self._btn(fwbar, "fw_get", self._get_firmware, kind="ghost").pack(side="right")

        # --- settings card
        c = self._card(top, "sec_cfg")
        g = tk.Frame(c, bg=C_CARD); g.pack(fill="x")
        self.v_ssid = self._entry(g, 0, 0, "f_ssid", "MyWiFi")
        self.v_wifi = self._entry(g, 0, 2, "f_wifi", "")
        self.v_host = self._entry(g, 1, 0, "f_host", "router")
        self.v_chan = self._entry(g, 1, 2, "f_chan", "1", width=8)
        self.v_admin = self._entry(g, 2, 0, "f_admin", "")
        self.v_rpass = self._entry(g, 2, 2, "f_rpass", "")
        mf = tk.Frame(c, bg=C_CARD); mf.pack(fill="x", pady=(8, 0))
        self.lbl_mode = self._lbl(mf, "mode"); self.lbl_mode.pack(side="left")
        self.v_mode = tk.StringVar(value="router")
        self.rb_router = tk.Radiobutton(mf, value="router", variable=self.v_mode,
                                        bg=C_CARD, selectcolor=C_CARD, font=(FONT, 10))
        self.rb_router.pack(side="left"); self.tx.append((self.rb_router, "mode_router"))
        self.rb_ap = tk.Radiobutton(mf, value="ap", variable=self.v_mode,
                                    bg=C_CARD, selectcolor=C_CARD, font=(FONT, 10))
        self.rb_ap.pack(side="left"); self.tx.append((self.rb_ap, "mode_ap"))
        self.v_pure = tk.BooleanVar(value=False)
        self.cb_pure = tk.Checkbutton(mf, variable=self.v_pure, bg=C_CARD,
                                      selectcolor=C_FIELD, font=(FONT, 10))
        self.cb_pure.pack(side="left", padx=24); self.tx.append((self.cb_pure, "pure"))
        # Wi-Fi security (WPA2 / WPA2+WPA3 / WPA3)
        sf = tk.Frame(c, bg=C_CARD); sf.pack(fill="x", pady=(8, 0))
        self.lbl_sec = self._lbl(sf, "f_security"); self.lbl_sec.pack(side="left")
        self.v_sec = tk.StringVar(value="wpa2")
        for val, key in [("wpa2", "sec_wpa2"), ("wpa2wpa3", "sec_wpa2wpa3"),
                         ("wpa3", "sec_wpa3")]:
            rb = tk.Radiobutton(sf, value=val, variable=self.v_sec, bg=C_CARD,
                                fg=C_INK, activebackground=C_CARD, selectcolor=C_CARD,
                                font=(FONT, 10), highlightthickness=0, bd=0)
            rb.pack(side="left", padx=(6, 12)); self.tx.append((rb, key))

    def _wheel(self, canvas):
        """Mouse-wheel scrolling scoped to whichever canvas the pointer is over,
        so the main view and the guide dialog never fight over the wheel."""
        def on(_):
            canvas.bind_all("<MouseWheel>",
                            lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))
        def off(_):
            canvas.unbind_all("<MouseWheel>")
        canvas.bind("<Enter>", on)
        canvas.bind("<Leave>", off)

    def _filerow(self, parent, key, validator):
        row = tk.Frame(parent, bg=C_CARD); row.pack(fill="x", pady=3)
        lab = self._lbl(row, key, width=52); lab.pack(side="left")
        var = tk.StringVar()
        ent = tk.Entry(row, textvariable=var, width=34, bg=C_FIELD, relief="flat",
                       highlightbackground=C_BORDER, highlightthickness=1,
                       font=(FONT, 10)); ent.pack(side="left", padx=6, ipady=3)
        status = tk.Label(row, text="", bg=C_CARD, width=22, anchor="w", font=(FONT, 9))
        status.pack(side="left", padx=4)

        def pick():
            p = filedialog.askopenfilename(title=self.t(key))
            if p:
                var.set(p)

        def check(*_):
            p = var.get().strip()
            if not p:
                status.config(text=""); return
            ok, why = validator(p)
            status.config(text=("✓ " + why) if ok else ("✗ " + why),
                          fg=(C_ACCENT if ok else C_DANGER))
        self._btn(row, "browse", pick).pack(side="left")
        var.trace_add("write", check)
        return var

    def _entry(self, g, r, col, key, default="", width=22):
        lab = self._lbl(g, key); lab.grid(row=r, column=col, sticky="e", padx=4, pady=4)
        var = tk.StringVar(value=default)
        e = tk.Entry(g, textvariable=var, width=width, bg=C_FIELD, relief="flat",
                     highlightbackground=C_BORDER, highlightthickness=1, font=(FONT, 10))
        e.grid(row=r, column=col + 1, sticky="w", padx=4, pady=4, ipady=3)
        return var

    # ---------------------------------------------------------------- i18n
    def _on_lang(self, _=None):
        self.lang = i18n.LANGS[self.cmb_lang.current()]
        self.retranslate()

    def retranslate(self):
        for w, key in self.tx:
            try:
                w.config(text=self.t(key))
            except Exception:
                pass
        # state label refresh
        if self.state:
            self._show_state(self.state)
        else:
            self.lbl_state.config(text=f"{self.t('state')}: {self.t('not_detected')}")
            self.chip.config(text="", bg=C_MUT)

    # ---------------------------------------------------------------- helpers
    def _refresh_adapters(self):
        items = net.list_wired_adapters()
        self._adapters = items
        labels = [f"{a['name']}  [{a['status']}, {a['ipv4'] or 'no IP'}]" for a in items]
        self.cmb_adapter["values"] = labels
        if labels:
            up = next((i for i, a in enumerate(items) if a["status"].lower() == "up"), 0)
            self.cmb_adapter.current(up)

    def _adapter(self):
        i = self.cmb_adapter.current()
        return self._adapters[i]["name"] if 0 <= i < len(self._adapters) else None

    # ---------------------------------------------------------------- firmware
    def _autofill_firmware(self):
        """Fill the firmware paths from the 'firmware' folder next to the program,
        so a bundled release needs zero browsing."""
        found = fw.discover()
        slot_to_var = {"keenetic": self.p_base, "padavan": self.p_pad,
                       "backup": self.p_backup}
        n = 0
        for slot, var in slot_to_var.items():
            p = found.get(slot)
            if p and not var.get().strip():
                var.set(p); n += 1
        if n:
            self.lbl_fw.config(text=f"{self.t('fw_ready')} ({n})")
            self.log.ok(f"firmware found next to the program: {n} file(s)")
        else:
            self.lbl_fw.config(text=self.t("fw_none"))

    def _get_firmware(self):
        if self.busy:
            return
        dest = fw.firmware_dir()

        def work():
            for slot in ("keenetic", "padavan", "backup"):
                try:
                    fw.download(slot, dest,
                                progress=lambda d, t: None, log=self.log)
                except Exception as e:
                    self.log.err(f"firmware download failed ({slot}): {e}")
            self.root.after(0, self._autofill_firmware)
        self._run(work)

    def _drain(self):
        try:
            while True:
                lvl, txt = self.q.get_nowait()
                self.txt.insert("end", f"[{lvl}] {txt}\n", lvl)
                self.txt.see("end")
        except queue.Empty:
            pass
        self.root.after(120, self._drain)

    def _set_busy(self, on):
        self.busy = on
        self.btn_start.config(state="disabled" if on else "normal")
        self.prog.start(12) if on else self.prog.stop()

    def _show_state(self, st):
        key = "s_" + st["state"]
        word = self.t(key)
        extra = ""
        if st["state"] == "stock":
            extra = f"  ·  {self.t('supported') if st['supported'] else self.t('unsupported')}"
        if st.get("model") and st["state"] in ("stock",):
            extra = f"  ·  {st['model']}" + extra
        self.lbl_state.config(text=f"{self.t('state')}: {word}{extra}")
        self.chip.config(text=word, bg=STATE_COLORS.get(st["state"], C_MUT))

    # ---------------------------------------------------------------- actions
    def _on_detect(self):
        ad = self._adapter()
        if not ad:
            messagebox.showwarning(APP, self.t("pick_adapter")); return
        if self.busy:
            return
        self._run(lambda: self._detect_worker(ad))

    def _detect_worker(self, ad):
        st = dev.detect(ad, self.log)
        self.state = st
        self.root.after(0, lambda: self._show_state(st))

    def _collect_cfg(self):
        return {"ssid": self.v_ssid.get().strip(), "wifi_pass": self.v_wifi.get().strip(),
                "hostname": self.v_host.get().strip(), "channel": self.v_chan.get().strip() or "1",
                "mode": self.v_mode.get(), "admin_pass": self.v_admin.get().strip() or None,
                "security": self.v_sec.get(), "uplink": "wired"}

    def _on_start(self):
        if self.busy:
            return
        ad = self._adapter()
        if not ad:
            messagebox.showwarning(APP, self.t("pick_adapter")); return
        tgt = self.target.get()
        cfg = self._collect_cfg()
        rpass = self.v_rpass.get().strip()

        if tgt == "keenetic":
            ok, why = assets.check_keenetic_base(self.p_base.get().strip())
            if not ok:
                messagebox.showerror(APP, self.t("err_base") + why); return
            if not (cfg["ssid"] and cfg["wifi_pass"] and cfg["hostname"]):
                messagebox.showerror(APP, self.t("fill_fields")); return
        if tgt == "padavan":
            ok, why = assets.check_padavan(self.p_pad.get().strip())
            if not ok:
                messagebox.showerror(APP, self.t("err_pad") + why); return
        if tgt == "rollback":
            ok, why = assets.check_full_image(self.p_backup.get().strip())
            if not ok:
                messagebox.showerror(APP, self.t("err_backup") + why); return

        if not messagebox.askyesno(APP, self.t("c_" + tgt) + self.t("c_tail")):
            return
        self._run(lambda: self._start_worker(tgt, ad, cfg, rpass))

    def _start_worker(self, tgt, ad, cfg, rpass):
        try:
            if tgt == "keenetic":
                flows.convert_to_keenetic(ad, OUT_DIR, self.p_base.get().strip(),
                                          self.p_env.get().strip() or None, rpass, cfg, self.log)
            elif tgt == "padavan":
                flows.convert_to_padavan(ad, OUT_DIR, self.p_pad.get().strip(), rpass, log=self.log)
            elif tgt == "rollback":
                flows.rollback_to_stock(ad, OUT_DIR, self.p_backup.get().strip(),
                                        self.v_pure.get(), rpass, self.log)
            elif tgt == "configure":
                flows.configure_keenetic(ad, self.v_admin.get().strip(), cfg, self.log)
            elif tgt == "backup":
                import time as _t
                out = os.path.join(OUT_DIR, f"backup-{_t.strftime('%Y%m%d-%H%M%S')}.bin")
                flows.backup_now(ad, out, self.log)
            elif tgt == "breed":
                flows.install_breed_on_stock(ad, rpass, self.log)
        except Exception as e:
            self.log.err(f"unexpected error: {e}")

    def _on_finish(self):
        ad = self._adapter()
        if ad:
            self._run(lambda: flows.restore_network(ad, self.log))

    def _run(self, fn):
        self._set_busy(True)
        def wrap():
            try:
                fn()
            finally:
                self.root.after(0, lambda: self._set_busy(False))
        threading.Thread(target=wrap, daemon=True).start()

    def _guide(self):
        # If the guide is already open, just bring it to the front instead of
        # stacking a second copy.
        old = getattr(self, "_guide_win", None)
        if old is not None and old.winfo_exists():
            old.deiconify(); old.lift(); old.focus_set()
            return

        tgt = self.target.get()
        common, steps = i18n.guide(self.lang, tgt)
        action = self.t("t_" + tgt)

        win = tk.Toplevel(self.root)
        self._guide_win = win
        win.title(self.t("guide_title"))
        win.configure(bg=C_CANVAS)
        win.geometry("640x640")
        win.minsize(560, 480)
        # transient but NOT grabbed: the window floats above the main window
        # (so it never hides behind it) yet the main window stays fully
        # clickable, so you can read a step and press Start / change the
        # dropdown at the same time. grab_set() would have blocked all of that.
        win.transient(self.root)
        win.bind("<Destroy>", lambda e: setattr(self, "_guide_win", None)
                 if e.widget is win else None)

        # header band
        hb = tk.Frame(win, bg=C_HEAD); hb.pack(fill="x")
        tk.Label(hb, text=self.t("guide_title"), bg=C_HEAD, fg="#ffffff",
                 font=(FONT, 15, "bold"), anchor="w").pack(fill="x", padx=18, pady=(12, 0))
        tk.Label(hb, text=self.t("guide_for") + action, bg=C_HEAD, fg="#8fc9b4",
                 font=(FONT, 10), anchor="w").pack(fill="x", padx=18, pady=(0, 12))

        # scrollable body
        mid = tk.Frame(win, bg=C_CANVAS); mid.pack(fill="both", expand=True)
        canvas = tk.Canvas(mid, bg=C_CANVAS, highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(mid, command=canvas.yview); sb.pack(side="right", fill="y")
        canvas.config(yscrollcommand=sb.set)
        inner = tk.Frame(canvas, bg=C_CANVAS)
        cid = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.config(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(cid, width=e.width))
        self._wheel(canvas)

        def section(title_text):
            tk.Label(inner, text=title_text, bg=C_CANVAS, fg=C_HEAD, anchor="w",
                     font=(FONT, 11, "bold")).pack(fill="x", padx=18, pady=(14, 6))

        def step_row(n, text):
            card = tk.Frame(inner, bg=C_CARD, highlightbackground=C_BORDER,
                            highlightthickness=1)
            card.pack(fill="x", padx=18, pady=4)
            badge = tk.Label(card, text=str(n), bg=C_ACCENT, fg="#ffffff",
                             font=(FONT, 11, "bold"), width=3)
            badge.pack(side="left", fill="y")
            tk.Label(card, text=text, bg=C_CARD, fg=C_INK, justify="left",
                     anchor="w", wraplength=500, font=(FONT, 10)).pack(
                         side="left", fill="x", expand=True, padx=12, pady=10)

        n = 1
        section(self.t("guide_common"))
        for s in common:
            step_row(n, s); n += 1
        section(self.t("guide_for") + action)
        for s in steps:
            step_row(n, s); n += 1

        # tip box
        tip = tk.Frame(inner, bg="#eaf4ef", highlightbackground=C_ACCENT,
                       highlightthickness=1)
        tip.pack(fill="x", padx=18, pady=(14, 18))
        tk.Label(tip, text=self.t("guide_tip"), bg="#eaf4ef", fg=C_ACCENT_D,
                 justify="left", anchor="w", wraplength=560,
                 font=(FONT, 10)).pack(fill="x", padx=12, pady=10)

        # footer (built directly so the throwaway dialog never leaks into self.tx)
        ft = tk.Frame(win, bg=C_CANVAS); ft.pack(fill="x")
        tk.Button(ft, text=self.t("close"), command=win.destroy, bg=C_ACCENT,
                  fg="#ffffff", activebackground=C_ACCENT_D, activeforeground="#ffffff",
                  relief="flat", bd=0, cursor="hand2", font=(FONT, 10, "bold"),
                  padx=16, pady=7, highlightthickness=0).pack(side="right",
                                                              padx=18, pady=12)
        win.bind("<Escape>", lambda e: win.destroy())

    def _help(self):
        docs = os.path.join(assets.base_dir(), "docs")
        order = [f"README.{self.lang}.pdf", "README.en.pdf", "README.pdf",
                 f"README.{self.lang}.html", "README.html"]
        for name in order:
            p = os.path.join(docs, name)
            if os.path.isfile(p):
                try:
                    os.startfile(p)
                except Exception:
                    webbrowser.open("file:///" + p.replace("\\", "/"))
                return
        messagebox.showinfo(APP, "See README next to the program.")


def main():
    if os.name == "nt" and not is_admin():
        r = tk.Tk(); r.withdraw()
        if messagebox.askyesno(APP, i18n.tr("en", "need_admin")):
            relaunch_as_admin()
        r.destroy()
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
