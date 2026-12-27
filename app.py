#!/usr/bin/env python3
# Xiaomi Flash Studio - GUI wizard (EN/RU/TR) to convert the Xiaomi Mi Router
# 4C / 4A (R4CM / R4AC, MT7628) between stock, KeeneticOS 5.2.2 and Padavan.
# The model is detected and model_safety() refuses a write to a wrong board.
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
VERSION = "1.4.0"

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
    "padavan": "#7a4fd0", "openwrt": "#c85a2a", "ghost": C_DANGER, "unknown": C_MUT,
}

# The flow targets (and their radio labels) for the Mi Router 4C / 4A.
# model_safety() still guards every write so a wrong-board image is refused.
TARGETS = [("keenetic", "t_keenetic"), ("padavan", "t_padavan"),
           ("rollback", "t_rollback"), ("configure", "t_configure"),
           ("backup", "t_backup"), ("breed", "t_breed")]

def _ellip(s, n):
    """Trim a string to n characters with a trailing … so a long status never
    runs off the edge of a row (the full text is shown in a hover tooltip)."""
    s = s or ""
    return s if len(s) <= n else s[: n - 1].rstrip() + "\u2026"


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
        # last NIC reachability verdict: None / "wired" / "wifi_only" / "none"
        self._nic_verdict = None
        os.makedirs(OUT_DIR, exist_ok=True)
        self.log = Logger(LOG_DIR)
        self.log.set_sink(lambda lvl, txt: self.q.put((lvl, txt)))
        self._build()
        self._apply_family("4c")   # build the 4C target radios + show its fw rows
        self.root.after(120, self._drain)
        self.retranslate()
        # when a flow needs Breed entered by hand, show the illustrated modal
        flows.MANUAL_BREED_PROMPT = self._ask_breed
        # when the unit's admin password isn't known, show the factory-reset help
        flows.LOGIN_FAILED_PROMPT = self._ask_login_failed
        self.log.info(f"{APP} {VERSION} ready. Output: {OUT_DIR}")
        self._refresh_adapters()
        self._autofill_firmware()
        # everything is built and populated -> reveal the fully-laid-out window
        # (it was withdrawn during _build so the small half-built frame never flashes)
        self.root.deiconify()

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
        body.wrap = wrap     # the outer frame, so a card can be hidden/shown whole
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

    def _dbtn(self, parent, text, cmd, kind="secondary"):
        """A button for throwaway dialogs: resolved text, NOT registered for
        retranslation (so repeated dialog opens don't grow self.tx)."""
        if kind == "accent":
            bg, fg, abg = C_ACCENT, "#ffffff", C_ACCENT_D
        elif kind == "ghost":
            bg, fg, abg = C_CARD, C_ACCENT, "#e7f3ee"
        else:
            bg, fg, abg = "#e9efec", C_INK, "#dde7e2"
        return tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg,
                         activebackground=abg, activeforeground=fg, relief="flat",
                         bd=0, cursor="hand2",
                         font=(FONT, 10, "bold" if kind == "accent" else "normal"),
                         padx=14, pady=7, highlightthickness=0)

    def _info_button(self, parent, cmd, bg=C_CARD):
        """A single round ⓘ help button (top-right corner) that replaces the old
        Info + Help text buttons: clicking it opens the help window, which has a
        button to the full PDF manual. Drawn as a font glyph (U+24D8), so the
        OS anti-aliases it — a Canvas oval looked jagged on the dark header."""
        base, hot = "#cfe9df", "#ffffff"
        lab = tk.Label(parent, text="\u24D8", bg=bg, fg=base, cursor="hand2",
                       takefocus=1, font=("Segoe UI Symbol", 17))
        lab.bind("<Enter>", lambda e: lab.config(fg=hot))
        lab.bind("<Leave>", lambda e: lab.config(fg=base))
        for seq in ("<Button-1>", "<Return>", "<space>"):
            lab.bind(seq, lambda e: cmd())
        return lab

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
        # hide the window while we build it, so the user never sees the small
        # half-laid-out frame flash before the real UI (revealed at the end of __init__)
        self.root.withdraw()
        # open centred on the screen (not top-left / OS-cascaded)
        w, h = 1000, 820
        self.root.update_idletasks()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = max(0, (sw - w) // 2), max(0, (sh - h) // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")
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
        # round ⓘ help button in the top-right corner (opens guide + PDF)
        self._info_btn = self._info_button(inner, self._guide, bg=C_HEAD)
        self._info_btn.pack(side="right", padx=(10, 0))
        # language selector (right, left of the ⓘ)
        self.cmb_lang = ttk.Combobox(inner, state="readonly", width=10,
                                     values=[i18n.LANG_NAMES[l] for l in i18n.LANGS])
        self.cmb_lang.current(i18n.LANGS.index(self.lang))
        self.cmb_lang.pack(side="right")
        self.cmb_lang.bind("<<ComboboxSelected>>", self._on_lang)
        self.lbl_lang = tk.Label(inner, bg=C_HEAD, fg="#8fc9b4", font=(FONT, 10))
        self.lbl_lang.pack(side="right", padx=(0, 8))
        self.tx.append((self.lbl_lang, "language"))
        subrow = tk.Frame(head, bg=C_HEAD)
        subrow.pack(fill="x", padx=18, pady=(0, 10))
        tk.Label(subrow, text="\u00A9 YyndamCode", bg=C_HEAD, fg="#6fae97",
                 font=(FONT, 9, "bold")).pack(side="right", padx=(10, 0))
        self.lbl_sub = tk.Label(subrow, bg=C_HEAD, fg="#bfe0d4", font=(FONT, 9),
                                anchor="w")
        self.lbl_sub.pack(side="left", fill="x", expand=True)
        self.tx.append((self.lbl_sub, "subtitle"))

        # body = scrollable cards (top, expand) + fixed log + fixed action bar (bottom)
        body = tk.Frame(self.root, bg=C_CANVAS)
        body.pack(fill="both", expand=True)

        # --- action bar pinned to the very bottom. Buttons WRAP onto more rows
        #     when the window is too narrow for the current language (Russian
        #     labels are long) so no button is ever clipped off the right edge.
        bar = tk.Frame(body, bg=C_CARD, highlightbackground=C_BORDER, highlightthickness=1)
        bar.pack(side="bottom", fill="x")
        barin = tk.Frame(bar, bg=C_CARD); barin.pack(fill="x", padx=16, pady=10)
        barin.pack_propagate(False)      # we drive its height from the reflow
        self._barin = barin
        self._bar_items = []             # left group, wraps across rows
        self._bar_right = []             # right group (progress), stays on row 0

        self.btn_start = self._btn(barin, "start", self._on_start, kind="accent", width=13)
        self._bar_items.append(self.btn_start)
        self._bar_items.append(self._btn(barin, "batch", self._batch, kind="ghost"))
        self._bar_items.append(self._btn(barin, "backups", self._backups, kind="ghost"))
        self._bar_items.append(self._btn(barin, "verify", self._on_verify, kind="ghost"))
        self._bar_items.append(self._btn(barin, "finish", self._on_finish))
        self._bar_items.append(self._btn(barin, "open_out", lambda: os.startfile(OUT_DIR)))
        self.prog = ttk.Progressbar(barin, mode="indeterminate", length=120,
                                    style="Flat.Horizontal.TProgressbar")
        self._bar_right.append(self.prog)
        barin.config(height=self.btn_start.winfo_reqheight())
        barin.bind("<Configure>", lambda e: self._reflow_bar(e.width))
        self.root.after_idle(self._reflow_bar)

        # --- log pinned just above the action bar (fixed, modest height)
        # The cards above sit inside the scroll canvas, so their right edge is
        # inset by the scrollbar gutter (~17px) PLUS their own 16px padding. Match
        # that on the right here so the log box and its Clear button line up with
        # the cards instead of poking out past them.
        logwrap = tk.Frame(body, bg=C_CANVAS)
        logwrap.pack(side="bottom", fill="x", padx=(16, 16 + 17), pady=(2, 8))
        loghead = tk.Frame(logwrap, bg=C_CANVAS)
        loghead.pack(fill="x", pady=(2, 8))
        self.lbl_log = self._lbl(loghead, "log", bg=C_CANVAS, fg=C_MUT,
                                 font=(FONT, 10, "bold"))
        self.lbl_log.pack(side="left", anchor="w")
        self.btn_clearlog = self._btn(loghead, "clear_log", self._clear_log,
                                      kind="ghost")
        self.btn_clearlog.pack(side="right")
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
        self._cards_root = top          # all input cards live here (locked while busy)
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
        self._btn(c, "nic_test", self._on_nic_test).pack(side="left", padx=(0, 6))
        self._btn(c, "detect", self._on_detect, kind="accent").pack(side="left")
        self.chip = tk.Label(c, text="", bg=C_MUT, fg="#fff", font=(FONT, 9, "bold"),
                             padx=10, pady=3)
        self.chip.pack(side="right")
        self.lbl_state = self._lbl(c, text="")
        self.lbl_state.pack(side="right", padx=10)

        # --- target card
        c = self._card(top, "sec_target")
        self.family = tk.StringVar(value="4c")   # kept for model_safety wiring
        self.target = tk.StringVar(value="keenetic")
        self._target_grid = tk.Frame(c, bg=C_CARD); self._target_grid.pack(fill="x")
        self._target_rbs = []   # built by _apply_family()

        # --- firmware card (Mi Router 4C / 4A images + the shared backup row).
        c = self._card(top, "sec_fw")
        self.fw_4c = tk.Frame(c, bg=C_CARD); self.fw_4c.pack(fill="x")
        self.p_base = self._filerow(self.fw_4c, "fw_base", assets.check_keenetic_base)
        self.p_env = self._filerow(self.fw_4c, "fw_env", assets.check_env_template)
        self.p_pad = self._filerow(self.fw_4c, "fw_pad", assets.check_padavan)
        self.p_backup = self._filerow(c, "fw_backup", assets.check_full_image)
        fwbar = tk.Frame(c, bg=C_CARD); fwbar.pack(fill="x", pady=(6, 0))
        self.lbl_fw = self._lbl(fwbar, text="", fg=C_MUT, font=(FONT, 9))
        self.lbl_fw.pack(side="left")
        self._btn(fwbar, "fw_get", self._get_firmware, kind="ghost").pack(side="right")

        # --- stock router password (needed to root a device that is STILL on the
        #     stock Xiaomi firmware before flashing; both the 4C and the 3C need it,
        #     so it lives in its own card that stays visible for either board - NOT
        #     inside the KeeneticOS-only settings card, which is hidden for the 3C)
        c = self.card_stok = self._card(top, "sec_stok")
        gs = tk.Frame(c, bg=C_CARD); gs.pack(fill="x")
        self.v_rpass = self._entry(gs, 0, 0, "f_rpass", "", secret=True, width=26)
        self.lbl_stok_hint = self._lbl(c, "stok_hint", fg=C_MUT, font=(FONT, 9),
                                       justify="left", wraplength=880)
        self.lbl_stok_hint.pack(anchor="w", fill="x", pady=(6, 0))
        # wrap the hint to the card width so it never runs off the right edge
        c.bind("<Configure>",
               lambda e, L=self.lbl_stok_hint: L.config(wraplength=max(220, e.width - 6)))

        # --- settings card (KeeneticOS config only; hidden for the 3C, which is
        #     set up in OpenWrt/Padavan's own web UI)
        c = self.card_cfg = self._card(top, "sec_cfg")
        g = tk.Frame(c, bg=C_CARD); g.pack(fill="x")
        self.v_ssid = self._entry(g, 0, 0, "f_ssid", "MyWiFi")
        self.v_wifi = self._entry(g, 0, 2, "f_wifi", "", secret=True)
        self.v_host = self._entry(g, 1, 0, "f_host", "router")
        self.v_chan = self._entry(g, 1, 2, "f_chan", "1", width=8)
        self.v_admin = self._entry(g, 2, 0, "f_admin", "", secret=True)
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
        status = tk.Label(row, text="", bg=C_CARD, width=24, anchor="w", font=(FONT, 9))
        status.pack(side="left", padx=4)
        status._full = ""
        self._tip(status, lambda s=status: s._full)

        def pick():
            p = filedialog.askopenfilename(title=self.t(key))
            if p:
                var.set(p)

        def check(*_):
            p = var.get().strip()
            if not p:
                status._full = ""; status.config(text=""); return
            ok, why = validator(p)
            full = ("✓ " + why) if ok else ("✗ " + why)
            status._full = full
            status.config(text=_ellip(full, 24), fg=(C_ACCENT if ok else C_DANGER))
        self._btn(row, "browse", pick).pack(side="left")
        var.trace_add("write", check)
        var.row = row        # so a firmware row can be shown/hidden per family
        return var

    def _entry(self, g, r, col, key, default="", width=22, secret=False):
        lab = self._lbl(g, key); lab.grid(row=r, column=col, sticky="e", padx=4, pady=4)
        var = tk.StringVar(value=default)
        if secret:
            # password field: masked by default with an eye button to reveal it
            holder = tk.Frame(g, bg=C_FIELD, highlightbackground=C_BORDER,
                              highlightthickness=1)
            holder.grid(row=r, column=col + 1, sticky="w", padx=4, pady=4)
            e = tk.Entry(holder, textvariable=var, width=width - 3, bg=C_FIELD,
                         relief="flat", highlightthickness=0, show="\u25CF",
                         font=(FONT, 10))
            e.pack(side="left", ipady=3, padx=(3, 0))
            eye = tk.Label(holder, text="\U0001F441", bg=C_FIELD, fg=C_MUT,
                           cursor="hand2", font=("Segoe UI Emoji", 11))
            eye.pack(side="right", padx=5)

            def toggle(_=None, e=e, eye=eye):
                if e.cget("show"):
                    e.config(show=""); eye.config(fg=C_ACCENT)
                else:
                    e.config(show="\u25CF"); eye.config(fg=C_MUT)
            eye.bind("<Button-1>", toggle)
            return var
        e = tk.Entry(g, textvariable=var, width=width, bg=C_FIELD, relief="flat",
                     highlightbackground=C_BORDER, highlightthickness=1, font=(FONT, 10))
        e.grid(row=r, column=col + 1, sticky="w", padx=4, pady=4, ipady=3)
        return var

    def _center(self, win, w, h):
        """Place a dialog centred over the main window (not the top-left corner)."""
        self.root.update_idletasks()
        mx, my = self.root.winfo_x(), self.root.winfo_y()
        mw, mh = self.root.winfo_width(), self.root.winfo_height()
        if mw <= 1:   # main window not mapped yet -> centre on screen
            mx, my, mw, mh = 0, 0, win.winfo_screenwidth(), win.winfo_screenheight()
        x = max(0, mx + (mw - w) // 2)
        y = max(0, my + (mh - h) // 2)
        win.geometry(f"{w}x{h}+{x}+{y}")

    def _tip(self, widget, getter):
        """Attach a hover tooltip to a widget. `getter` returns the full text to
        show (called each time, so a changing status stays correct); an empty
        string shows nothing."""
        state = {"win": None}

        def show(_=None):
            text = getter() if callable(getter) else getter
            if not text or state["win"]:
                return
            tw = tk.Toplevel(widget); tw.wm_overrideredirect(True)
            tw.configure(bg=C_INK)
            tk.Label(tw, text=text, bg=C_INK, fg="#ffffff", font=(FONT, 9),
                     justify="left", padx=8, pady=4).pack()
            tw.update_idletasks()
            x = widget.winfo_rootx()
            y = widget.winfo_rooty() + widget.winfo_height() + 2
            tw.geometry(f"+{x}+{y}")
            state["win"] = tw

        def hide(_=None):
            if state["win"]:
                state["win"].destroy(); state["win"] = None
        widget.bind("<Enter>", show)
        widget.bind("<Leave>", hide)

    # ---------------------------------------------------------------- i18n
    def _on_lang(self, _=None):
        self.lang = i18n.LANGS[self.cmb_lang.current()]
        self.retranslate()
        # if the help window is open, rebuild it in the new language but keep it
        # exactly where the user put it (don't snap back to the docked spot)
        g = getattr(self, "_guide_win", None)
        if g is not None and g.winfo_exists():
            geo = g.geometry()
            g.destroy()
            self._guide(geometry=geo)

    def _clear_log(self):
        self.txt.delete("1.0", "end")

    def _reflow_bar(self, width=None):
        # Lay the action-bar buttons left-to-right, wrapping to a new row when
        # the next button wouldn't fit. The right group (progress) sits on row 0.
        bar = getattr(self, "_barin", None)
        if bar is None:
            return
        if width is None:
            width = bar.winfo_width()
        if width <= 1:
            return
        hgap, vgap = 6, 6
        btnh = self._bar_items[0].winfo_reqheight() if self._bar_items else 24
        right_w = sum(w.winfo_reqwidth() for w in self._bar_right)
        if self._bar_right:
            right_w += hgap
        x = y = rowh = 0
        row = 0
        for w in self._bar_items:
            ww, wh = w.winfo_reqwidth(), w.winfo_reqheight()
            avail = width - (right_w if row == 0 else 0)
            if x > 0 and x + ww > avail:        # doesn't fit -> next row
                x = 0; y += rowh + vgap; rowh = 0; row += 1
            w.place(x=x, y=y)
            x += ww + hgap
            rowh = max(rowh, wh)
        total = y + rowh
        # right-aligned group on row 0, vertically centred against a button row
        rx = width
        for w in reversed(self._bar_right):
            ww, wh = w.winfo_reqwidth(), w.winfo_reqheight()
            rx -= ww
            w.place(x=max(0, rx), y=max(0, (btnh - wh) // 2))
            rx -= hgap
        bar.config(height=max(total, btnh))

    def retranslate(self):
        for w, key in self.tx:
            try:
                w.config(text=self.t(key))
            except Exception:
                pass
        # labels changed width -> re-wrap the action bar for the new language
        self.root.after_idle(self._reflow_bar)
        # state label refresh
        if self.state:
            self._show_state(self.state)
        else:
            self.lbl_state.config(text=f"{self.t('state')}: {self.t('not_detected')}")
            self.chip.config(text="", bg=C_MUT)

    def _apply_family(self, fam=None):
        """Build the Mi Router 4C / 4A target radios and show its firmware rows.
        Kept as a single call (Detect also calls it) now that only the 4C family
        remains; model_safety() still guards every write."""
        self.family.set("4c")
        # rebuild the target radios
        for rb in self._target_rbs:
            try:
                rb.destroy()
            except Exception:
                pass
        self.tx = [(w, k) for (w, k) in self.tx if w not in self._target_rbs]
        self._target_rbs = []
        opts = TARGETS
        if self.target.get() not in [v for v, _ in opts]:
            self.target.set(opts[0][0])
        for i, (val, key) in enumerate(opts):
            rb = tk.Radiobutton(self._target_grid, value=val, variable=self.target,
                                bg=C_CARD, fg=C_INK, activebackground=C_CARD,
                                selectcolor=C_CARD, font=(FONT, 10), anchor="w",
                                highlightthickness=0, bd=0)
            rb.grid(row=i // 2, column=i % 2, sticky="w", padx=4, pady=3)
            self.tx.append((rb, key)); self._target_rbs.append(rb)
        # firmware rows + the KeeneticOS settings card
        self.fw_4c.pack_forget(); self.fw_4c.pack(fill="x", before=self.p_backup.row)
        self.card_cfg.wrap.pack_forget()
        self.card_cfg.wrap.pack(fill="x", padx=16, pady=(0, 10))
        self.retranslate()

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

    # ---------------------------------------------------------------- NIC test
    def _nic_probe(self):
        """From every adapter that holds an IP, try to reach the router. A PC can
        have the router on a cable AND reach 192.168.1.1 over Wi-Fi (home gateway),
        so this tells the two apart. Runs in a worker thread (blocking I/O)."""
        adapters = net.list_all_adapters()
        wired = wifi = None
        for a in adapters:
            if not a.get("ipv4"):
                continue
            ok, rip = net.adapter_reaches_router(a["ipv4"])
            if not ok:
                continue
            if a["kind"] == "wired" and wired is None:
                wired = (a, rip)
            elif a["kind"] == "wifi" and wifi is None:
                wifi = (a, rip)
        return {"adapters": adapters, "wired": wired, "wifi": wifi}

    def _on_nic_test(self):
        if self.busy:
            return
        self._run(lambda: self._nic_worker(report=True))

    def _nic_worker(self, report=True):
        res = self._nic_probe()
        self.root.after(0, lambda: self._nic_report(res, report))

    def _select_wired(self, name):
        """Point the adapter combobox at the wired NIC that reached the router."""
        for i, a in enumerate(self._adapters):
            if a["name"] == name:
                self.cmb_adapter.current(i)
                return True
        # not in the (wired-only) list yet -> rebuild and try once more
        self._refresh_adapters()
        for i, a in enumerate(self._adapters):
            if a["name"] == name:
                self.cmb_adapter.current(i)
                return True
        return False

    def _nic_report(self, res, report):
        """Apply a probe result: on a wired hit select that NIC and go green; when
        the router answers ONLY over Wi-Fi, go red and (the owner's rule) refuse to
        flash -- a Wi-Fi link can drop mid-write and brick the device."""
        if res["wired"]:
            a, rip = res["wired"]
            self._nic_verdict = "wired"
            self._select_wired(a["name"])
            self.chip.config(text=self.t("nic_ok"), bg=C_ACCENT)
            self.log.ok(f"router reachable on cable: {a['name']} -> {rip}")
            if report:
                messagebox.showinfo(
                    APP, self.t("nic_found_wired").format(name=a["name"], ip=rip))
        elif res["wifi"]:
            a, rip = res["wifi"]
            self._nic_verdict = "wifi_only"
            self.chip.config(text=self.t("nic_wifi"), bg=C_DANGER)
            self.log.warn(f"router reachable only over Wi-Fi ({a['name']} -> {rip}) "
                          f"-- flashing blocked, a cable is required")
            if report:
                messagebox.showwarning(APP, self.t("nic_only_wifi").format(ip=rip))
        else:
            self._nic_verdict = "none"
            self.chip.config(text=self.t("nic_none"), bg=C_MUT)
            self.log.info("router not reachable from any adapter yet")
            if report:
                messagebox.showwarning(APP, self.t("nic_none_msg"))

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

        # the 4C / 4A images + the backup
        slots = ("keenetic", "padavan", "backup")

        def work():
            for slot in slots:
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
        # while a flow runs, the START button shows a clear "working" label (not
        # just a greyed-out "START") and the progress bar animates
        if on:
            # disabledforeground keeps the white "WORKING…" readable on the green
            # button (a disabled tk button greys its text to near-invisible)
            self.btn_start.config(state="disabled", text=self.t("running"),
                                  disabledforeground="#ffffff")
        else:
            self.btn_start.config(state="normal", text=self.t("start"))
        # lock every input while a flow runs, so SSID / password / firmware paths
        # can't be changed mid-flash
        self._set_inputs_enabled(not on)
        self.prog.start(12) if on else self.prog.stop()

    def _set_inputs_enabled(self, on):
        """Enable/disable every input in the cards (and the other action buttons)
        so nothing can be edited while a flow is running. START is handled apart."""
        state = "normal" if on else "disabled"

        def walk(w):
            for c in w.winfo_children():
                cls = c.winfo_class()
                try:
                    if cls == "TCombobox":
                        c.config(state=("readonly" if on else "disabled"))
                    elif cls in ("Entry", "Radiobutton", "Checkbutton", "Button",
                                 "TButton"):
                        c.config(state=state)
                except tk.TclError:
                    pass
                walk(c)
        root = getattr(self, "_cards_root", None)
        if root is not None:
            walk(root)
        for b in getattr(self, "_bar_items", []):
            if b is not self.btn_start:
                try:
                    b.config(state=state)
                except tk.TclError:
                    pass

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
        # First work out where the router actually answers -- cable vs Wi-Fi. The
        # probe is blocking (runs here in the worker); applying it touches widgets,
        # so that part is marshalled onto the Tk main loop.
        res = self._nic_probe()

        def apply_nic():
            self._nic_report(res, report=False)
            if self._nic_verdict == "wifi_only":
                messagebox.showwarning(
                    APP, self.t("nic_only_wifi").format(ip="192.168.1.1"))
        self.root.after(0, apply_nic)

        st = dev.detect(ad, self.log)
        self.state = st
        fam = st.get("family")

        def done():
            if fam and fam != self.family.get():
                self._apply_family(fam)
                self.log.info(f"device family set to {dev.FAMILIES[fam]['label']}")
            self._show_state(st)
        self.root.after(0, done)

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

        # Flashing must run over a cable. If the last probe found the router ONLY
        # on Wi-Fi, refuse -- a dropped Wi-Fi link mid-write bricks the device.
        if self._nic_verdict == "wifi_only":
            messagebox.showerror(APP, self.t("nic_block_wifi")); return
        # The chosen adapter must have a live link (cable plugged in). Breed gives
        # link-up with no IP yet, so we check the link, not the address.
        sel = next((a for a in self._adapters if a["name"] == ad), None)
        if sel and sel["status"].lower() != "up":
            messagebox.showerror(APP, self.t("nic_no_link")); return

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

    def _ask_main(self, kind, title, msg):
        """Ask the user a yes/no (or show an error) from a worker thread, safely.
        Marshals the dialog onto the Tk main loop and blocks the worker for the answer."""
        ev = threading.Event(); res = {"v": False}
        def show():
            try:
                if kind == "yesno":
                    res["v"] = messagebox.askyesno(title, msg)
                else:
                    messagebox.showerror(title, msg)
            finally:
                ev.set()
        self.root.after(0, show)
        ev.wait()
        return res["v"]

    def _ask_breed(self):
        """Illustrated 'enter Breed by hand' modal, called from a worker thread.
        Blocks the worker until the user answers. Returns True to keep waiting
        for Breed, False to cancel the flow."""
        ev = threading.Event(); res = {"v": False}
        def show():
            try:
                res["v"] = self._breed_dialog()
            finally:
                ev.set()
        self.root.after(0, show)
        ev.wait()
        return res["v"]

    def _draw_breed_art(self, cv, w):
        """Draw a simple vector router with its RESET button and power jack, so
        the step the user has to do by hand is obvious without reading. Redrawn
        on resize so it stays centred."""
        cv.delete("all")
        h = 150
        cx = w / 2
        teal, line, amber, hot = C_HEAD, "#2c6f58", "#e0a300", C_DANGER

        def rrect(x1, y1, x2, y2, r, **kw):
            pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r,
                   x2, y2, x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r,
                   x1, y1 + r, x1, y1]
            return cv.create_polygon(pts, smooth=True, **kw)

        bw, bh = 300, 64
        bx1, by1 = cx - bw / 2, 56
        bx2, by2 = cx + bw / 2, 56 + bh
        # two antennas
        for ax in (bx1 + 40, bx2 - 40):
            cv.create_line(ax, by1, ax, by1 - 34, width=5, fill=teal, capstyle="round")
            cv.create_oval(ax - 5, by1 - 44, ax + 5, by1 - 34, fill=teal, outline="")
        # body
        rrect(bx1, by1, bx2, by2, 14, fill=teal, outline="")
        rrect(bx1 + 8, by1 + 8, bx2 - 8, by2 - 8, 10, fill="", outline="#1c5a46")
        # blinking LED on the body with little rays
        lx, ly = bx1 + 36, (by1 + by2) / 2
        cv.create_oval(lx - 7, ly - 7, lx + 7, ly + 7, fill=amber, outline="")
        for dx, dy in ((-15, 0), (15, 0), (0, -15), (0, 15)):
            cv.create_line(lx + dx * 0.7, ly + dy * 0.7, lx + dx, ly + dy,
                           width=2, fill=amber, capstyle="round")
        # RESET button on the body + down arrow + label above
        rx, ry = cx + 30, (by1 + by2) / 2
        cv.create_oval(rx - 9, ry - 9, rx + 9, ry + 9, fill=hot, outline="#ffffff", width=2)
        cv.create_line(rx, by1 - 22, rx, by1 - 4, width=3, fill=hot, capstyle="round")
        cv.create_polygon(rx - 6, by1 - 10, rx + 6, by1 - 10, rx, by1 - 2,
                          fill=hot, outline="")
        cv.create_text(rx, by1 - 30, text=self.t("breed_reset"), fill=hot,
                       font=(FONT, 9, "bold"))
        # power jack on the right with an arrow pushing in + label below
        px = bx2 + 6
        py = (by1 + by2) / 2
        cv.create_rectangle(px, py - 8, px + 16, py + 8, fill=line, outline="")
        cv.create_line(px + 54, py, px + 22, py, width=3, fill=line, capstyle="round")
        cv.create_polygon(px + 30, py - 6, px + 30, py + 6, px + 20, py,
                          fill=line, outline="")
        cv.create_text(px + 20, by2 + 16, text=self.t("breed_power"), fill=C_MUT,
                       font=(FONT, 9, "bold"), anchor="w")

    def _breed_dialog(self):
        """Modal with a drawn router illustration + numbered steps. Runs on the
        Tk main thread, blocks with wait_window, returns bool."""
        win = tk.Toplevel(self.root)
        win.title(self.t("breed_title")); win.configure(bg=C_CANVAS)
        win.minsize(540, 560)
        win.transient(self.root)
        self._center(win, 600, 600)
        choice = {"v": False}

        hb = tk.Frame(win, bg=C_HEAD); hb.pack(fill="x")
        tk.Label(hb, text=self.t("breed_title"), bg=C_HEAD, fg="#ffffff",
                 font=(FONT, 15, "bold"), anchor="w").pack(fill="x", padx=18, pady=(14, 2))
        tk.Label(hb, text=self.t("breed_intro"), bg=C_HEAD, fg="#bfe0d4", anchor="w",
                 wraplength=556, justify="left", font=(FONT, 9)).pack(
                     fill="x", padx=18, pady=(0, 14))

        cv = tk.Canvas(win, bg=C_CANVAS, height=150, highlightthickness=0)
        cv.pack(fill="x", padx=16, pady=(14, 4))
        cv.bind("<Configure>", lambda e: self._draw_breed_art(cv, e.width))

        steps = tk.Frame(win, bg=C_CANVAS); steps.pack(fill="x", padx=20, pady=(6, 4))
        for i in range(1, 5):
            row = tk.Frame(steps, bg=C_CANVAS); row.pack(fill="x", pady=3)
            badge = tk.Label(row, text=str(i), bg=C_ACCENT, fg="#ffffff",
                             font=(FONT, 10, "bold"), width=2)
            badge.pack(side="left", padx=(0, 10))
            tk.Label(row, text=self.t(f"breed_s{i}"), bg=C_CANVAS, fg=C_INK, anchor="w",
                     justify="left", wraplength=476, font=(FONT, 10)).pack(
                         side="left", fill="x", expand=True)

        tk.Label(win, text=self.t("breed_note"), bg=C_CANVAS, fg=C_MUT, anchor="w",
                 justify="left", wraplength=540, font=(FONT, 9)).pack(
                     fill="x", padx=20, pady=(6, 4))

        ft = tk.Frame(win, bg=C_CANVAS); ft.pack(fill="x", side="bottom")
        def ok():
            choice["v"] = True; win.destroy()
        def cancel():
            choice["v"] = False; win.destroy()
        self._dbtn(ft, self.t("breed_continue"), ok, kind="accent").pack(
            side="right", padx=(6, 16), pady=12)
        self._dbtn(ft, self.t("breed_cancel"), cancel).pack(side="right", pady=12)
        win.protocol("WM_DELETE_WINDOW", cancel)
        win.bind("<Escape>", lambda e: cancel())

        win.update_idletasks()
        win.grab_set()
        win.wait_window()
        return choice["v"]

    def _ask_login_failed(self, kind="keenetic"):
        """Show the 'couldn't log in -> reset the router' help, from a worker
        thread. Informational (one OK button); blocks until acknowledged.
        kind='stock' tunes the steps for a still-stock Xiaomi (Mi WiFi setup)."""
        ev = threading.Event()
        def show():
            try:
                self._factory_reset_dialog(kind)
            finally:
                ev.set()
        self.root.after(0, show)
        ev.wait()

    def _factory_reset_dialog(self, kind="keenetic"):
        """Illustrated help shown when the unit's admin password isn't known: how to
        type the current one, or factory-reset the router. Runs on the Tk main
        thread, blocks with wait_window."""
        pfx = "frs_" if kind == "stock" else "fr_"
        win = tk.Toplevel(self.root)
        win.title(self.t(pfx + "title")); win.configure(bg=C_CANVAS)
        win.minsize(540, 540); win.transient(self.root)
        self._center(win, 600, 580)

        hb = tk.Frame(win, bg=C_DANGER); hb.pack(fill="x")
        tk.Label(hb, text="⚠  " + self.t(pfx + "title"), bg=C_DANGER, fg="#ffffff",
                 font=(FONT, 15, "bold"), anchor="w").pack(fill="x", padx=18, pady=(14, 2))
        tk.Label(hb, text=self.t(pfx + "intro"), bg=C_DANGER, fg="#ffe3e5", anchor="w",
                 wraplength=556, justify="left", font=(FONT, 9)).pack(
                     fill="x", padx=18, pady=(0, 14))

        cv = tk.Canvas(win, bg=C_CANVAS, height=150, highlightthickness=0)
        cv.pack(fill="x", padx=16, pady=(14, 4))
        cv.bind("<Configure>", lambda e: self._draw_breed_art(cv, e.width))

        steps = tk.Frame(win, bg=C_CANVAS); steps.pack(fill="x", padx=20, pady=(6, 4))
        for i in range(1, 4):
            row = tk.Frame(steps, bg=C_CANVAS); row.pack(fill="x", pady=3)
            badge = tk.Label(row, text=str(i), bg=C_ACCENT, fg="#ffffff",
                             font=(FONT, 10, "bold"), width=2)
            badge.pack(side="left", padx=(0, 10), anchor="n")
            tk.Label(row, text=self.t(f"{pfx}s{i}"), bg=C_CANVAS, fg=C_INK, anchor="w",
                     justify="left", wraplength=476, font=(FONT, 10)).pack(
                         side="left", fill="x", expand=True)

        tk.Label(win, text=self.t("fr_note"), bg=C_CANVAS, fg=C_MUT, anchor="w",
                 justify="left", wraplength=540, font=(FONT, 9)).pack(
                     fill="x", padx=20, pady=(6, 4))

        ft = tk.Frame(win, bg=C_CANVAS); ft.pack(fill="x", side="bottom")
        self._dbtn(ft, self.t("fr_ok"), win.destroy, kind="accent").pack(
            side="right", padx=16, pady=12)
        win.protocol("WM_DELETE_WINDOW", win.destroy)
        win.bind("<Escape>", lambda e: win.destroy())
        win.update_idletasks()
        win.grab_set()
        win.wait_window()

    def _safety_gate(self, tgt, ad):
        """Run the model safety check before a destructive flash. Returns True to
        proceed. Blocks (False) on an unknown/absent board; warns-and-asks on a
        model we're not sure about."""
        if tgt not in ("keenetic", "padavan", "rollback", "breed"):
            return True
        v = flows.model_safety(ad, tgt, self.log)
        if v["level"] == "block":
            self._ask_main("error", self.t("ms_block_t"), v["msg"])
            return False
        if v["level"] == "warn":
            return self._ask_main("yesno", self.t("ms_title"),
                                  v["msg"] + "\n\n" + self.t("ms_proceed") + "?")
        return True

    def _start_worker(self, tgt, ad, cfg, rpass):
        try:
            if not self._safety_gate(tgt, ad):
                self.log.warn("stopped at the model check - nothing was written")
                return
            ok = False
            if tgt == "keenetic":
                ok = flows.convert_to_keenetic(ad, OUT_DIR, self.p_base.get().strip(),
                                               self.p_env.get().strip() or None, rpass, cfg, self.log)
            elif tgt == "padavan":
                ok = flows.convert_to_padavan(ad, OUT_DIR, self.p_pad.get().strip(), rpass, log=self.log)
            elif tgt == "rollback":
                ok = flows.rollback_to_stock(ad, OUT_DIR, self.p_backup.get().strip(),
                                             self.v_pure.get(), rpass, self.log)
            elif tgt == "configure":
                ok = flows.configure_keenetic(ad, self.v_admin.get().strip(), cfg, self.log)
            elif tgt == "backup":
                import time as _t
                out = os.path.join(OUT_DIR, f"backup-{_t.strftime('%Y%m%d-%H%M%S')}.bin")
                ok = flows.backup_now(ad, out, self.log)
            elif tgt == "breed":
                ok = flows.install_breed_on_stock(ad, rpass, self.log)
            # post-flash verification screen for the flows that change firmware/config
            if ok and tgt in ("keenetic", "padavan", "rollback", "configure"):
                res = flows.verify_device(ad, tgt, cfg, self.log)
                self.root.after(0, lambda: self._verify_dialog(res))
        except Exception as e:
            self.log.err(f"unexpected error: {e}")

    def _on_finish(self):
        ad = self._adapter()
        if ad:
            def work():
                flows.restore_network(ad, self.log)
                # the cable adapter's IP changes back to DHCP here — refresh the
                # picker so it shows the live IP, not the flash-time 192.168.1.2
                self.root.after(0, self._refresh_adapters)
            self._run(work)

    def _run(self, fn):
        self._set_busy(True)
        def wrap():
            try:
                fn()
            finally:
                self.root.after(0, lambda: self._set_busy(False))
        threading.Thread(target=wrap, daemon=True).start()

    def _guide(self, target=None, geometry=None):
        # If the guide is already open, just bring it to the front instead of
        # stacking a second copy.
        old = getattr(self, "_guide_win", None)
        if old is not None and old.winfo_exists():
            old.deiconify(); old.lift(); old.focus_set()
            return

        # target is None for the main Info button (use the chosen flow) or a
        # literal flow name like "batch" when a dialog opens its own guide.
        tgt = target or self.target.get()
        common, steps = i18n.guide(self.lang, tgt)
        # action label: prefer the "t_<flow>" verb, fall back to the plain key
        # (used by "batch", which has no t_ verb of its own).
        action = self.t("t_" + tgt)
        if action == "t_" + tgt:
            action = self.t(tgt)

        win = tk.Toplevel(self.root)
        self._guide_win = win
        win.title(self.t("guide_title"))
        win.configure(bg=C_CANVAS)
        win.minsize(560, 480)
        if geometry:
            # keep wherever the user moved/sized it (used on a language switch)
            win.geometry(geometry)
        else:
            # dock to the RIGHT of the main window, same top and same height,
            # so the two sit side by side. Fall back to the left, or clamp, if
            # there is no room on the right.
            self.root.update_idletasks()
            mw, mh = self.root.winfo_width(), self.root.winfo_height()
            mx, my = self.root.winfo_x(), self.root.winfo_y()
            sw = self.root.winfo_screenwidth()
            gw, gap = 640, 6
            gx = mx + mw + gap
            if gx + gw > sw:
                left = mx - gw - gap
                gx = left if left >= 0 else max(0, sw - gw)
            win.geometry(f"{gw}x{mh}+{gx}+{my}")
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
        # open the full PDF manual from inside the help window
        tk.Button(ft, text=self.t("guide_pdf"), command=self._help, bg="#e9efec",
                  fg=C_INK, activebackground="#dde7e2", activeforeground=C_INK,
                  relief="flat", bd=0, cursor="hand2", font=(FONT, 10),
                  padx=14, pady=7, highlightthickness=0).pack(side="left",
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

    # ---------------------------------------------------------------- verify
    def _on_verify(self):
        if self.busy:
            return
        ad = self._adapter()
        if not ad:
            messagebox.showwarning(APP, self.t("pick_adapter")); return
        tgt = self.target.get()
        cfg = self._collect_cfg()
        def work():
            res = flows.verify_device(ad, tgt, cfg, self.log)
            self.root.after(0, lambda: self._verify_dialog(res))
        self._run(work)

    def _verify_dialog(self, res):
        win = tk.Toplevel(self.root)
        win.title(self.t("vf_title")); win.configure(bg=C_CANVAS)
        win.minsize(480, 360); win.transient(self.root)
        self._center(win, 560, 460)
        ok = res.get("ok")
        band = C_ACCENT if ok else C_DANGER
        hb = tk.Frame(win, bg=band); hb.pack(fill="x")
        tk.Label(hb, text=("✓  " if ok else "⚠  ") + self.t("vf_pass" if ok else "vf_fail"),
                 bg=band, fg="#ffffff", font=(FONT, 14, "bold"), anchor="w").pack(
                     fill="x", padx=18, pady=14)
        body = tk.Frame(win, bg=C_CANVAS); body.pack(fill="both", expand=True, padx=16, pady=12)
        st = res.get("state", "?"); mdl = res.get("model", "")
        self._lbl(body, text=f"{self.t('state')}: {st}" + (f"  ·  {mdl}" if mdl else ""),
                  bg=C_CANVAS, fg=C_MUT, font=(FONT, 10)).pack(anchor="w", pady=(0, 8))
        for label, good, detail in res.get("checks", []):
            row = tk.Frame(body, bg=C_CARD, highlightbackground=C_BORDER, highlightthickness=1)
            row.pack(fill="x", pady=3)
            tk.Label(row, text="✓" if good else "✗", bg=C_CARD,
                     fg=C_ACCENT if good else C_DANGER, font=(FONT, 13, "bold"),
                     width=3).pack(side="left", pady=8)
            tx = tk.Frame(row, bg=C_CARD); tx.pack(side="left", fill="x", expand=True, pady=6)
            tk.Label(tx, text=label, bg=C_CARD, fg=C_INK, anchor="w",
                     font=(FONT, 10, "bold")).pack(fill="x")
            if detail:
                tk.Label(tx, text=detail, bg=C_CARD, fg=C_MUT, anchor="w",
                         font=(FONT, 9)).pack(fill="x")
        ft = tk.Frame(win, bg=C_CANVAS); ft.pack(fill="x")
        tk.Button(ft, text=self.t("close"), command=win.destroy, bg=C_ACCENT, fg="#fff",
                  activebackground=C_ACCENT_D, relief="flat", bd=0, cursor="hand2",
                  font=(FONT, 10, "bold"), padx=16, pady=7).pack(side="right", padx=16, pady=10)
        win.bind("<Escape>", lambda e: win.destroy())

    # ---------------------------------------------------------------- backups
    def _backups(self):
        old = getattr(self, "_bm_win", None)
        if old is not None and old.winfo_exists():
            old.deiconify(); old.lift(); return
        win = tk.Toplevel(self.root); self._bm_win = win
        win.title(self.t("bm_title")); win.configure(bg=C_CANVAS)
        win.minsize(640, 400); win.transient(self.root); self._center(win, 720, 480)
        win.bind("<Destroy>", lambda e: setattr(self, "_bm_win", None)
                 if e.widget is win else None)
        hb = tk.Frame(win, bg=C_HEAD); hb.pack(fill="x")
        tk.Label(hb, text=self.t("bm_title"), bg=C_HEAD, fg="#fff",
                 font=(FONT, 14, "bold"), anchor="w").pack(fill="x", padx=16, pady=(12, 0))
        tk.Label(hb, text=self.t("bm_intro"), bg=C_HEAD, fg="#bfe0d4", anchor="w",
                 wraplength=680, justify="left", font=(FONT, 9)).pack(fill="x", padx=16, pady=(2, 12))

        cols = ("file", "mac", "size", "type", "date")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=12)
        for c, w in zip(cols, (240, 150, 80, 90, 120)):
            tree.heading(c, text=self.t("bm_c_" + c)); tree.column(c, width=w, anchor="w")
        tree.pack(fill="both", expand=True, padx=16, pady=(10, 6))
        empty = self._lbl(win, "bm_none", bg=C_CANVAS, fg=C_MUT, font=(FONT, 10))

        def human(n):
            return f"{n/1024/1024:.1f} MB" if n >= 1024 * 1024 else f"{n//1024} KB"

        def reload_list():
            for i in tree.get_children():
                tree.delete(i)
            import glob, time as _t
            files = sorted(glob.glob(os.path.join(OUT_DIR, "*.bin")),
                           key=os.path.getmtime, reverse=True)
            for p in files:
                info = assets.image_info(p)
                mac = info["mac"] or self.t("bm_mac_unknown")
                date = _t.strftime("%Y-%m-%d %H:%M", _t.localtime(os.path.getmtime(p)))
                tree.insert("", "end", iid=p,
                            values=(os.path.basename(p), mac, human(info["size"]),
                                    info["kind"], date))
            if files:
                empty.pack_forget()
            else:
                empty.pack(pady=8)

        def selected():
            s = tree.selection()
            return s[0] if s else None

        def do_restore():
            p = selected()
            if not p:
                messagebox.showwarning(APP, self.t("bm_pick")); return
            ad = self._adapter()
            if not ad:
                messagebox.showwarning(APP, self.t("pick_adapter")); return
            if not messagebox.askyesno(APP, self.t("c_rollback") + "\n\n" + os.path.basename(p)):
                return
            rpass = self.v_rpass.get().strip()
            def work():
                flows.rollback_to_stock(ad, OUT_DIR, p, False, rpass, self.log)
            self._run(work)

        def do_delete():
            p = selected()
            if not p:
                messagebox.showwarning(APP, self.t("bm_pick")); return
            if not messagebox.askyesno(APP, self.t("bm_delete") + "?\n\n" + os.path.basename(p)):
                return
            try:
                os.remove(p)
            except OSError as e:
                self.log.err(f"delete failed: {e}")
            reload_list()

        def do_backup():
            ad = self._adapter()
            if not ad:
                messagebox.showwarning(APP, self.t("pick_adapter")); return
            import time as _t
            out = os.path.join(OUT_DIR, f"backup-{_t.strftime('%Y%m%d-%H%M%S')}.bin")
            def work():
                flows.backup_now(ad, out, self.log)
                self.root.after(0, reload_list)
            self._run(work)

        bar = tk.Frame(win, bg=C_CANVAS); bar.pack(fill="x", padx=16, pady=(0, 12))
        self._dbtn(bar, self.t("bm_restore"), do_restore, kind="accent").pack(side="left")
        self._dbtn(bar, self.t("bm_backupnow"), do_backup).pack(side="left", padx=6)
        self._dbtn(bar, self.t("bm_delete"), do_delete).pack(side="left")
        self._dbtn(bar, self.t("bm_openfolder"), lambda: os.startfile(OUT_DIR)).pack(side="left", padx=6)
        self._dbtn(bar, self.t("bm_refresh"), reload_list).pack(side="left")
        reload_list()

    # ---------------------------------------------------------------- batch
    def _batch(self):
        old = getattr(self, "_ba_win", None)
        if old is not None and old.winfo_exists():
            old.deiconify(); old.lift(); return
        win = tk.Toplevel(self.root); self._ba_win = win
        win.title(self.t("ba_title")); win.configure(bg=C_CANVAS)
        win.minsize(620, 480); win.transient(self.root); self._center(win, 700, 560)
        win.bind("<Destroy>", lambda e: setattr(self, "_ba_win", None)
                 if e.widget is win else None)
        self._ba_stop = False

        hb = tk.Frame(win, bg=C_HEAD); hb.pack(fill="x")
        tk.Label(hb, text=self.t("ba_title"), bg=C_HEAD, fg="#fff",
                 font=(FONT, 14, "bold"), anchor="w").pack(fill="x", padx=16, pady=(12, 0))
        tk.Label(hb, text=self.t("ba_intro") + "\n" + self.t("ba_shared"), bg=C_HEAD,
                 fg="#bfe0d4", anchor="w", wraplength=660, justify="left",
                 font=(FONT, 9)).pack(fill="x", padx=16, pady=(2, 12))

        # add-row form
        add = tk.Frame(win, bg=C_CANVAS); add.pack(fill="x", padx=16, pady=(10, 4))
        self._lbl(add, "ba_c_name", bg=C_CANVAS).pack(side="left")
        e_name = tk.Entry(add, width=14, bg=C_FIELD, relief="flat",
                          highlightbackground=C_BORDER, highlightthickness=1, font=(FONT, 10))
        e_name.pack(side="left", padx=(4, 10), ipady=2)
        self._lbl(add, "ba_c_chan", bg=C_CANVAS).pack(side="left")
        e_chan = tk.Entry(add, width=5, bg=C_FIELD, relief="flat",
                          highlightbackground=C_BORDER, highlightthickness=1, font=(FONT, 10))
        e_chan.pack(side="left", padx=(4, 10), ipady=2)
        self._lbl(add, "ba_c_mode", bg=C_CANVAS).pack(side="left")
        cmb_mode = ttk.Combobox(add, state="readonly", width=8, values=["ap", "router"])
        cmb_mode.current(0); cmb_mode.pack(side="left", padx=(4, 10))

        cols = ("name", "chan", "mode", "status")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=9)
        for c, w in zip(cols, (240, 90, 120, 180)):
            tree.heading(c, text=self.t("ba_c_" + c)); tree.column(c, width=w, anchor="w")
        tree.pack(fill="both", expand=True, padx=16, pady=(6, 6))

        CHANS = ["1", "6", "11"]

        def prefill():
            n = len(tree.get_children()) + 1
            e_name.delete(0, "end"); e_name.insert(0, f"ap{n}")
            e_chan.delete(0, "end"); e_chan.insert(0, CHANS[(n - 1) % 3])
        prefill()

        def add_row():
            name = e_name.get().strip() or f"ap{len(tree.get_children())+1}"
            chan = e_chan.get().strip() or "1"
            tree.insert("", "end", values=(name, chan, cmb_mode.get(), self.t("ba_st_wait")))
            prefill()

        def remove_row():
            for i in tree.selection():
                tree.delete(i)

        self._dbtn(add, self.t("ba_add"), add_row, kind="accent").pack(side="left", padx=(4, 6))
        self._dbtn(add, self.t("ba_remove"), remove_row).pack(side="left")

        status = self._lbl(win, text="", bg=C_CANVAS, fg=C_MUT, font=(FONT, 10))
        status.pack(anchor="w", padx=16)

        def set_status(iid, key):
            vals = list(tree.item(iid, "values")); vals[3] = self.t(key)
            tree.item(iid, values=vals)

        def run_batch():
            # shared validation from the main window
            ok, _why = assets.check_keenetic_base(self.p_base.get().strip())
            if not ok:
                messagebox.showerror(APP, self.t("ba_need_image")); return
            base = self._collect_cfg()
            if not (base["ssid"] and base["wifi_pass"]):
                messagebox.showerror(APP, self.t("ba_need_wifi")); return
            iids = tree.get_children()
            if not iids:
                messagebox.showerror(APP, self.t("ba_need_rows")); return
            ad = self._adapter()
            if not ad:
                messagebox.showwarning(APP, self.t("pick_adapter")); return
            rpass = self.v_rpass.get().strip()
            self._ba_stop = False

            def work():
                good = bad = 0
                for iid in iids:
                    if self._ba_stop:
                        break
                    name, chan, mode, _ = tree.item(iid, "values")
                    cont = self._ask_main("yesno", self.t("ba_title"),
                                          self.t("ba_connect").format(
                                              n=good + bad + 1, name=name, ch=chan))
                    if not cont:
                        self.root.after(0, lambda i=iid: set_status(i, "ba_st_skip"))
                        continue
                    self.root.after(0, lambda i=iid: set_status(i, "ba_st_run"))
                    cfg = dict(base, hostname=name, channel=chan, mode=mode)
                    try:
                        if not self._safety_gate("keenetic", ad):
                            self.root.after(0, lambda i=iid: set_status(i, "ba_st_skip"))
                            continue
                        r = flows.convert_to_keenetic(
                            ad, OUT_DIR, self.p_base.get().strip(),
                            self.p_env.get().strip() or None, rpass, cfg, self.log)
                        if r:
                            good += 1
                            self.root.after(0, lambda i=iid: set_status(i, "ba_st_ok"))
                        else:
                            bad += 1
                            self.root.after(0, lambda i=iid: set_status(i, "ba_st_fail"))
                    except Exception as e:
                        bad += 1
                        self.log.err(f"batch unit '{name}' failed: {e}")
                        self.root.after(0, lambda i=iid: set_status(i, "ba_st_fail"))
                msg = self.t("ba_done").format(ok=good, fail=bad)
                self.log.ok(msg)
                self.root.after(0, lambda: status.config(text=msg))
            self._run(work)

        bar = tk.Frame(win, bg=C_CANVAS); bar.pack(fill="x", padx=16, pady=12)
        self._dbtn(bar, self.t("ba_run"), run_batch, kind="accent").pack(side="left")
        self._dbtn(bar, self.t("ba_stop"), lambda: setattr(self, "_ba_stop", True)).pack(side="left", padx=6)
        self._dbtn(bar, self.t("info"), lambda: self._guide("batch"), kind="ghost").pack(side="right")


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
