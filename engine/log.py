# Logging that fans out to the GUI (callback) and a persistent log file.
# English code/comments by project convention; user-facing strings live in the GUI layer.

import os
import sys
import time
import threading

_LOCK = threading.Lock()


class Logger:
    """Thread-safe logger: appends to a file and forwards every line to an
    optional sink callable (the GUI installs one to print into its console)."""

    def __init__(self, log_dir):
        os.makedirs(log_dir, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        self.path = os.path.join(log_dir, f"flash-{stamp}.log")
        self._sink = None
        self._fh = open(self.path, "a", encoding="utf-8", buffering=1)
        self.info(f"log file: {self.path}")

    def set_sink(self, fn):
        """fn(level:str, text:str) -> None. Called for every message."""
        self._sink = fn

    def _emit(self, level, text):
        line = f"{time.strftime('%H:%M:%S')} [{level}] {text}"
        with _LOCK:
            try:
                self._fh.write(line + "\n")
            except Exception:
                pass
        if self._sink:
            try:
                self._sink(level, text)
            except Exception:
                pass

    def info(self, text):
        self._emit("INFO", text)

    def ok(self, text):
        self._emit("OK", text)

    def warn(self, text):
        self._emit("WARN", text)

    def err(self, text):
        self._emit("ERR", text)

    def step(self, text):
        self._emit("STEP", text)

    def close(self):
        try:
            self._fh.close()
        except Exception:
            pass
