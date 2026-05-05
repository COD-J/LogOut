"""
wiper.py — deletes all browser session data after processes are confirmed dead.

Returns structured results so the GUI can show exactly what failed and why,
instead of failing silently.
"""

import os
import shutil
import time
import logging

from config import (
    IS_WINDOWS,
    CHROMIUM_ROOTS, CHROMIUM_FILE_TARGETS, CHROMIUM_DIR_TARGETS,
    FIREFOX_ROOT,   FIREFOX_FILE_TARGETS,  FIREFOX_DIR_TARGETS,
    TELEGRAM_ROOT,
)

log = logging.getLogger("wiper")

# ── Result container ──────────────────────────────────────────────────────────

class WipeResult:
    def __init__(self):
        self.deleted  = 0
        self.skipped  = 0          # path didn't exist — not an error
        self.failures = []         # list of (path, reason_str)

    def merge(self, other: "WipeResult"):
        self.deleted  += other.deleted
        self.skipped  += other.skipped
        self.failures += other.failures

    @property
    def success(self) -> bool:
        return len(self.failures) == 0

    def summary(self) -> str:
        parts = [f"{self.deleted} items wiped"]
        if self.skipped:
            parts.append(f"{self.skipped} already gone")
        if self.failures:
            parts.append(f"{len(self.failures)} FAILED")
        return " · ".join(parts)


# ── Core deletion with retry ──────────────────────────────────────────────────

def _delete(path: str, result: WipeResult, retries: int = 3, delay: float = 0.5):
    """
    Delete a single file or folder tree.
    On Windows, retries up to `retries` times if the file is locked.
    Records outcome into result.
    """
    if not os.path.exists(path):
        result.skipped += 1
        return

    for attempt in range(retries):
        try:
            if os.path.isdir(path):
                shutil.rmtree(path, ignore_errors=False)
            else:
                os.remove(path)
            result.deleted += 1
            log.debug("Deleted: %s", path)
            return
        except PermissionError as e:
            if attempt < retries - 1:
                time.sleep(delay)
            else:
                reason = f"LOCKED — {e}"
                result.failures.append((path, reason))
                log.warning("Failed (locked): %s — %s", path, e)
        except FileNotFoundError:
            result.skipped += 1
            return
        except Exception as e:
            result.failures.append((path, str(e)))
            log.error("Failed: %s — %s", path, e)
            return


# ── Profile enumerators ───────────────────────────────────────────────────────

def _chromium_profiles(user_data_root: str) -> list[str]:
    """
    Return all profile folder paths inside a Chromium User Data root.
    Profiles are named Default, Profile 1, Profile 2, ...
    Also catches any folder that contains a 'Preferences' file.
    """
    if not os.path.isdir(user_data_root):
        return []

    profiles = []
    for entry in os.listdir(user_data_root):
        full = os.path.join(user_data_root, entry)
        if not os.path.isdir(full):
            continue
        is_standard = entry == "Default" or entry.startswith("Profile")
        has_prefs   = os.path.isfile(os.path.join(full, "Preferences"))
        if is_standard or has_prefs:
            profiles.append(full)
    return profiles


def _firefox_profiles(profiles_root: str) -> list[str]:
    """
    Return all Firefox profile folders (folders ending in .default or
    .default-release, plus any folder containing a cookies.sqlite file).
    """
    if not os.path.isdir(profiles_root):
        return []

    profiles = []
    for entry in os.listdir(profiles_root):
        full = os.path.join(profiles_root, entry)
        if not os.path.isdir(full):
            continue
        is_standard = entry.endswith(".default") or entry.endswith(".default-release")
        has_cookies = os.path.isfile(os.path.join(full, "cookies.sqlite"))
        if is_standard or has_cookies:
            profiles.append(full)
    return profiles


# ── Per-browser wipers ────────────────────────────────────────────────────────

def wipe_chromium_browser(browser_key: str) -> WipeResult:
    """
    Wipe all session data for one Chromium-family browser (chrome, edge, brave…).
    """
    result = WipeResult()
    root = CHROMIUM_ROOTS.get(browser_key)
    if not root or not os.path.isdir(root):
        return result

    profiles = _chromium_profiles(root)
    if not profiles:
        log.info("No profiles found for %s at %s", browser_key, root)
        return result

    for profile in profiles:
        log.info("Wiping profile: %s", profile)
        for fname in CHROMIUM_FILE_TARGETS:
            _delete(os.path.join(profile, fname), result)
        for dname in CHROMIUM_DIR_TARGETS:
            _delete(os.path.join(profile, dname), result)

    return result


def wipe_firefox() -> WipeResult:
    result = WipeResult()
    profiles = _firefox_profiles(FIREFOX_ROOT)

    for profile in profiles:
        log.info("Wiping Firefox profile: %s", profile)
        for fname in FIREFOX_FILE_TARGETS:
            _delete(os.path.join(profile, fname), result)
        for dname in FIREFOX_DIR_TARGETS:
            _delete(os.path.join(profile, dname), result)

    return result


def wipe_telegram() -> WipeResult:
    result = WipeResult()
    _delete(TELEGRAM_ROOT, result)
    return result


# ── Master wipe ───────────────────────────────────────────────────────────────

def wipe_all(selected: list[str]) -> WipeResult:
    """
    Wipe session data for every app in `selected`.
    selected: list of keys from PROCESS_MAP, e.g. ["chrome", "firefox", "telegram"]

    Returns a merged WipeResult with totals and all failures.
    """
    total = WipeResult()

    chromium_browsers = {"chrome", "chromium", "edge", "brave"}

    for key in selected:
        if key in chromium_browsers:
            r = wipe_chromium_browser(key)
            log.info("%s: %s", key, r.summary())
            total.merge(r)

        elif key == "firefox":
            r = wipe_firefox()
            log.info("firefox: %s", r.summary())
            total.merge(r)

        elif key == "telegram":
            r = wipe_telegram()
            log.info("telegram: %s", r.summary())
            total.merge(r)

        # discord / slack don't have local session files to wipe (web-only),
        # killing the process is sufficient for those

    return total
