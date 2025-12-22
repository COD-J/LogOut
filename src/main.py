import os
import time
import psutil
import tkinter as tk
from tkinter import messagebox
import threading
import shutil

# List of apps to watch
WATCH_LIST = [
    "chrome.exe", "msedge.exe", "firefox.exe", "brave.exe",
    "discord.exe", "steam.exe", "spotify.exe", "telegram.exe"
]

detected_apps = set()
running = True


def get_local_appdata():
    return os.environ.get('LOCALAPPDATA', '')


def get_roaming_appdata():
    return os.environ.get('APPDATA', '')


def kill_process_by_name(proc_name):
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'].lower() == proc_name.lower():
            try:
                proc.kill()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass


def clear_browser_cookies():
    local_appdata = get_local_appdata()
    roaming_appdata = get_roaming_appdata()

    cookie_paths = []

    # Chrome & Edge & Brave
    if local_appdata:
        cookie_paths.extend([
            os.path.join(
                local_appdata, r"Google\Chrome\User Data\Default\Network\Cookies"),
            os.path.join(
                local_appdata, r"Google\Chrome\User Data\Default\Network\Cookies-journal"),
            os.path.join(
                local_appdata, r"Microsoft\Edge\User Data\Default\Network\Cookies"),
            os.path.join(
                local_appdata, r"Microsoft\Edge\User Data\Default\Network\Cookies-journal"),
            os.path.join(
                local_appdata, r"BraveSoftware\Brave-Browser\User Data\Default\Network\Cookies"),
            os.path.join(
                local_appdata, r"BraveSoftware\Brave-Browser\User Data\Default\Network\Cookies-journal"),
        ])

    # Firefox
    if roaming_appdata:
        firefox_profiles = os.path.join(
            roaming_appdata, r"Mozilla\Firefox\Profiles")
        if os.path.exists(firefox_profiles):
            for item in os.listdir(firefox_profiles):
                profile_path = os.path.join(firefox_profiles, item)
                if os.path.isdir(profile_path):
                    cookie_paths.append(os.path.join(
                        profile_path, "cookies.sqlite"))
                    cookie_paths.append(os.path.join(
                        profile_path, "cookies.sqlite-wal"))

    deleted_count = 0
    for path in cookie_paths:
        if os.path.exists(path):
            try:
                os.remove(path)
                deleted_count += 1
            except Exception as e:
                print(f"Failed to delete {path}: {e}")

    return deleted_count

def clear_telegram_session():
    roaming_appdata = get_roaming_appdata()
    if roaming_appdata:
        tdata_path = os.path.join(roaming_appdata, r"Telegram Desktop\tdata")
        if os.path.exists(tdata_path):
            try:
                # Deleting tdata folder resets Telegram completely (logs out)
                shutil.rmtree(tdata_path, ignore_errors=True)
                print("Telegram session cleared.")
            except Exception as e:
                print(f"Failed to clear Telegram session: {e}")

def perform_logout():
    # 1. Kill Apps
    for app in detected_apps:
        kill_process_by_name(app)

    # Also kill browsers even if not detected, just to be safe for cookie clearing
    kill_process_by_name("chrome.exe")
    kill_process_by_name("msedge.exe")
    kill_process_by_name("firefox.exe")
    kill_process_by_name("brave.exe")
    kill_process_by_name("telegram.exe")

    # 2. Wait
    time.sleep(2)

    # 3. Clear Cookies & Sessions
    clear_browser_cookies()
    clear_telegram_session()

    detected_apps.clear()
    update_label()
    messagebox.showinfo(
        "Session Ended", "All apps closed and browser cookies cleared.\nYou are now logged out.")


def monitor_loop():
    while running:
        for proc in psutil.process_iter(['name']):
            try:
                name = proc.info['name'].lower()
                if name in WATCH_LIST:
                    if name not in detected_apps:
                        detected_apps.add(name)
                        # Update UI in main thread
                        root.after(0, update_label)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        time.sleep(2)


def update_label():
    text = "Monitoring Session...\nDetected Apps:\n"
    if not detected_apps:
        text += "(None yet)"
    else:
        for app in detected_apps:
            text += app + "\n"
    status_label.config(text=text)


def on_closing():
    global running
    running = False
    root.destroy()


# GUI Setup
root = tk.Tk()
root.title("Auto Log Out Manager (Python)")
root.geometry("400x250")

status_label = tk.Label(root, text="Monitoring Session...", justify=tk.LEFT)
status_label.pack(pady=20)

logout_btn = tk.Button(root, text="LOG OUT ALL", command=perform_logout,
                       bg="red", fg="white", font=("Arial", 12, "bold"), height=2, width=20)
logout_btn.pack(pady=20)

# Start Monitor Thread
monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
monitor_thread.start()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
