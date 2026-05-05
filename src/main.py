"""
main.py — LogOut GUI
Wires the button to the full kill → verify dead → wipe flow.
All failures surface in the GUI — nothing fails silently.
"""

import threading
import logging
import tkinter as tk
from tkinter import scrolledtext
import psutil
import time

from config import PROCESS_MAP, IS_WINDOWS, VERSION
from wiper import wipe_all

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    filename="logout_errors.log",
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
)
log = logging.getLogger("main")

# ── Colours ───────────────────────────────────────────────────────────────────
BG       = "#1a1a2e"
SURFACE  = "#16213e"
ACCENT   = "#e94560"
TEXT     = "#e0e0e0"
MUTED    = "#7070a0"
SUCCESS  = "#4caf7d"
WARNING  = "#ffcc44"
FAIL     = "#ff6b6b"

# ── Process killer ────────────────────────────────────────────────────────────

def _kill_all(keys: list[str]) -> dict:
    """
    Kill every process for the selected app keys.
    Returns {"killed": [...], "not_running": [...]}
    """
    target_names = set()
    for key in keys:
        win_name, lin_names = PROCESS_MAP[key]
        if IS_WINDOWS:
            target_names.add(win_name.lower())
        else:
            for n in lin_names:
                target_names.add(n.lower())

    killed = []

    for proc in psutil.process_iter(["name", "pid"]):
        try:
            name = (proc.info["name"] or "").lower()
            if name in target_names:
                proc.kill()
                if name not in killed:
                    killed.append(name)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    not_running = []
    for key in keys:
        win_name, lin_names = PROCESS_MAP[key]
        check = win_name.lower() if IS_WINDOWS else lin_names[0].lower()
        if check not in [k.lower() for k in killed]:
            not_running.append(key)

    return {"killed": killed, "not_running": not_running}


def _wait_until_dead(keys: list[str], timeout: int = 12) -> list[str]:
    """
    Wait until all processes for the selected keys are gone.
    Returns list of keys that are still alive after timeout.
    """
    target_names = set()
    for key in keys:
        win_name, lin_names = PROCESS_MAP[key]
        if IS_WINDOWS:
            target_names.add(win_name.lower())
        else:
            for n in lin_names:
                target_names.add(n.lower())

    alive = set()
    deadline = time.time() + timeout
    while time.time() < deadline:
        alive = set()
        for proc in psutil.process_iter(["name"]):
            try:
                name = (proc.info["name"] or "").lower()
                if name in target_names:
                    alive.add(name)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        if not alive:
            return []
        time.sleep(0.4)

    timed_out = []
    for key in keys:
        win_name, lin_names = PROCESS_MAP[key]
        check = win_name.lower() if IS_WINDOWS else lin_names[0].lower()
        if check in alive:
            timed_out.append(key)
    return timed_out


# ── GUI ───────────────────────────────────────────────────────────────────────

class LogOutApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title(f"LogOut  v{VERSION}")
        self.geometry("500x600")
        self.resizable(False, False)
        self.configure(bg=BG)
        self._build_ui()

    def _build_ui(self):
        tk.Label(self, text="LogOut", font=("Segoe UI", 26, "bold"),
                 bg=BG, fg=ACCENT).pack(pady=(28, 2))
        tk.Label(self, text="Kill apps · Wipe every session file · Leave no trace",
                 font=("Segoe UI", 9), bg=BG, fg=MUTED).pack(pady=(0, 20))

        # Checkboxes
        box_frame = tk.Frame(self, bg=SURFACE, padx=20, pady=14,
                             highlightbackground="#2a2a4a", highlightthickness=1)
        box_frame.pack(fill="x", padx=24)
        tk.Label(box_frame, text="Select what to log out of:",
                 font=("Segoe UI", 9, "bold"), bg=SURFACE, fg=MUTED).pack(anchor="w", pady=(0, 8))

        self._checks = {}
        LABELS = {
            "chrome":   "Google Chrome",
            "chromium": "Chromium",
            "edge":     "Microsoft Edge",
            "firefox":  "Firefox",
            "brave":    "Brave",
            "telegram": "Telegram",
            "discord":  "Discord",
            "slack":    "Slack",
        }
        for key, label in LABELS.items():
            var = tk.BooleanVar(value=True)
            self._checks[key] = var
            tk.Checkbutton(
                box_frame, text=label, variable=var,
                bg=SURFACE, fg=TEXT, selectcolor=SURFACE,
                activebackground=SURFACE, activeforeground=TEXT,
                font=("Segoe UI", 10), anchor="w",
            ).pack(fill="x", pady=1)

        # Status
        self._status = tk.Label(self, text="Ready.", font=("Segoe UI", 9, "italic"),
                                bg=BG, fg=MUTED, wraplength=450)
        self._status.pack(pady=(18, 6))

        # Progress bar
        self._bar_canvas = tk.Canvas(self, width=452, height=4, bg=SURFACE,
                                     highlightthickness=0)
        self._bar_canvas.pack(padx=24)
        self._bar_rect = self._bar_canvas.create_rectangle(0, 0, 0, 4,
                                                           fill=ACCENT, width=0)

        # Log box (shown only when there is output)
        self._log_frame = tk.Frame(self, bg=BG)
        self._log_box = scrolledtext.ScrolledText(
            self._log_frame, width=56, height=8, state="disabled",
            bg=SURFACE, fg=TEXT, font=("Courier New", 8),
            relief="flat", borderwidth=0,
        )
        self._log_box.pack(fill="both", expand=True, padx=24)

        # Button
        self._btn = tk.Button(
            self, text="  LOG OUT ALL  ",
            font=("Segoe UI", 13, "bold"),
            bg=ACCENT, fg="white",
            activebackground="#c73652", activeforeground="white",
            relief="flat", cursor="hand2", padx=18, pady=10,
            command=self._start,
        )
        self._btn.pack(pady=(14, 24))

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _set_status(self, msg: str, color: str = TEXT):
        self.after(0, lambda: self._status.config(text=msg, fg=color))

    def _set_progress(self, pct: float):
        width = int(452 * max(0.0, min(1.0, pct)))
        self.after(0, lambda: self._bar_canvas.coords(self._bar_rect, 0, 0, width, 4))

    def _log(self, line: str):
        def _do():
            self._log_box.config(state="normal")
            self._log_box.insert("end", line + "\n")
            self._log_box.see("end")
            self._log_box.config(state="disabled")
            if not self._log_frame.winfo_ismapped():
                self._log_frame.pack(fill="x", pady=(8, 0))
        self.after(0, _do)

    def _set_btn(self, enabled: bool, text: str = "  LOG OUT ALL  "):
        def _do():
            self._btn.config(
                state="normal" if enabled else "disabled",
                text=text,
                bg=ACCENT if enabled else "#5a2030",
            )
        self.after(0, _do)

    # ── Logout flow ───────────────────────────────────────────────────────────

    def _start(self):
        selected = [k for k, v in self._checks.items() if v.get()]
        if not selected:
            self._set_status("Nothing selected.", MUTED)
            return

        self._log_box.config(state="normal")
        self._log_box.delete("1.0", "end")
        self._log_box.config(state="disabled")
        if self._log_frame.winfo_ismapped():
            self._log_frame.pack_forget()

        self._set_progress(0)
        self._set_btn(False, "  Working…  ")
        threading.Thread(target=self._run, args=(selected,), daemon=True).start()

    def _run(self, selected: list[str]):
        # Step 1 — Kill
        self._set_status("Step 1 / 3  —  Killing processes…", WARNING)
        self._set_progress(0.1)

        kill_result = _kill_all(selected)
        if kill_result["killed"]:
            self._log(f"Killed:      {', '.join(kill_result['killed'])}")
        if kill_result["not_running"]:
            self._log(f"Not running: {', '.join(kill_result['not_running'])}")

        # Step 2 — Confirm dead
        self._set_status("Step 2 / 3  —  Confirming everything is dead…", WARNING)
        self._set_progress(0.3)

        timed_out = _wait_until_dead(selected, timeout=12)
        if timed_out:
            self._log(f"WARNING: still alive after 12s: {', '.join(timed_out)}")
            self._log("Wiping anyway — some files may be locked.")
        else:
            self._log("All processes confirmed dead.")

        # Step 3 — Wipe
        self._set_status("Step 3 / 3  —  Wiping session data…", WARNING)
        self._set_progress(0.6)

        result = wipe_all(selected)
        self._set_progress(1.0)

        # Report outcome
        if result.failures:
            self._set_status(
                f"Done with warnings — {result.deleted} wiped, "
                f"{len(result.failures)} locked (see log).",
                FAIL,
            )
            for path, reason in result.failures:
                self._log(f"FAILED  {reason}")
                self._log(f"        {path}")
        else:
            self._set_status(
                f"Done. {result.deleted} items wiped. Browser knows nothing.",
                SUCCESS,
            )
            self._log("Full wipe complete — no sessions remain.")

        self._set_btn(True)
        log.info("Wipe complete: %s", result.summary())


if __name__ == "__main__":
    app = LogOutApp()
    app.mainloop()
