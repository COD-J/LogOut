import os
import platform

VERSION     = "1.0.0"
GITHUB_REPO = "your-username/logout"
GITHUB_API  = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"

OS         = platform.system()          # "Windows" or "Linux"
IS_WINDOWS = OS == "Windows"
IS_LINUX   = OS == "Linux"

# ── Apps to kill ─────────────────────────────────────────────────────────────
# Windows exe names  →  Linux process names
PROCESS_MAP = {
    "chrome":   ("chrome.exe",   ["chrome", "google-chrome", "google-chrome-stable"]),
    "chromium": ("chromium.exe", ["chromium", "chromium-browser"]),
    "edge":     ("msedge.exe",   ["msedge", "microsoft-edge", "microsoft-edge-stable"]),
    "firefox":  ("firefox.exe",  ["firefox", "firefox-esr"]),
    "brave":    ("brave.exe",    ["brave", "brave-browser"]),
    "telegram": ("Telegram.exe", ["telegram-desktop", "Telegram"]),
    "discord":  ("Discord.exe",  ["discord", "Discord"]),
    "slack":    ("slack.exe",    ["slack"]),
}

# ── Chromium-family profile data roots ───────────────────────────────────────
if IS_WINDOWS:
    CHROMIUM_ROOTS = {
        "chrome":   os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data"),
        "chromium": os.path.expandvars(r"%LOCALAPPDATA%\Chromium\User Data"),
        "edge":     os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\User Data"),
        "brave":    os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\User Data"),
    }
    FIREFOX_ROOT = os.path.expandvars(r"%APPDATA%\Mozilla\Firefox\Profiles")
    TELEGRAM_ROOT = os.path.expandvars(r"%APPDATA%\Telegram Desktop\tdata")

else:  # Linux — will be supplemented by discover.py at runtime
    CHROMIUM_ROOTS = {
        "chrome":   os.path.expanduser("~/.config/google-chrome"),
        "chromium": os.path.expanduser("~/.config/chromium"),
        "edge":     os.path.expanduser("~/.config/microsoft-edge"),
        "brave":    os.path.expanduser("~/.config/BraveSoftware/Brave-Browser"),
    }
    FIREFOX_ROOT  = os.path.expanduser("~/.mozilla/firefox")
    TELEGRAM_ROOT = os.path.expanduser("~/.local/share/TelegramDesktop/tdata")

# ── What to delete inside each Chromium profile folder ───────────────────────
CHROMIUM_FILE_TARGETS = [
    "Cookies",
    "Cookies-journal",
    "Login Data",
    "Login Data For Account",
    "Login Data-journal",
    "Web Data",
    "Web Data-journal",
    "History",
    "History-journal",
    "Visited Links",
    "Last Session",
    "Last Tabs",
    "Current Session",
    "Current Tabs",
    "Secure Preferences",
    "Extension Cookies",
]

CHROMIUM_DIR_TARGETS = [
    "Local Storage",
    "Session Storage",
    "IndexedDB",
    "Service Workers",
    "Cache",
    "Code Cache",
    "GPUCache",
    "Network",           # newer Chrome stores Cookies here too
    "Sync Data",
    "Extension State",
    "databases",
    "Sessions",
    "blob_storage",
    "FileSystem",
    "Platform Notifications",
]

# ── What to delete inside each Firefox profile folder ────────────────────────
FIREFOX_FILE_TARGETS = [
    "cookies.sqlite",
    "cookies.sqlite-wal",
    "cookies.sqlite-shm",
    "webappsstore.sqlite",
    "webappsstore.sqlite-wal",
    "webappsstore.sqlite-shm",
    "formhistory.sqlite",
    "logins.json",
    "key4.db",
    "sessionstore.jsonlz4",
]

FIREFOX_DIR_TARGETS = [
    "storage",
    "cache2",
    "startupCache",
    "shader-cache",
    "sessionstore-backups",
]
