import os
import time
import psutil
import tkinter as tk
from tkinter import messagebox
import threading
import shutil
from tkinter import ttk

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
    update_tree()
    messagebox.showinfo(
        "Session Ended", "All apps closed and browser cookies cleared.\nYou are now logged out.")


def monitor_loop():
    while running:
        found_new = False
        for proc in psutil.process_iter(['name']):
            try:
                name = proc.info['name'].lower()
                if name in WATCH_LIST:
                    if name not in detected_apps:
                        detected_apps.add(name)
                        found_new = True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        if found_new:
            root.after(0, update_tree)

        time.sleep(2)


def update_tree():
    # Clear current items
    for item in tree.get_children():
        tree.delete(item)

    if not detected_apps:
        return

    for app in detected_apps:
        # Note: Exact URL extraction requires browser extensions or complex automation
        detail = "Unknown (URL access restricted)"
        if "chrome" in app or "edge" in app or "firefox" in app or "brave" in app:
            detail = "Browser Session"
        tree.insert("", tk.END, values=(app, detail))


def get_associated_details(app_name):
    details = []
    local = get_local_appdata()
    roaming = get_roaming_appdata()

    # Browser detection
    is_browser = any(x in app_name for x in [
                     "chrome", "edge", "firefox", "brave"])

    if is_browser:
        details.append("Active Tabs: [URL access restricted by OS security]")
        details.append("Session Type: Browser Cookies & History")

    if "chrome" in app_name and local:
        details.append(
            f"Cookie File: {os.path.join(local, r'Google\Chrome\User Data\Default\Network\Cookies')}")
    elif "edge" in app_name and local:
        details.append(
            f"Cookie File: {os.path.join(local, r'Microsoft\Edge\User Data\Default\Network\Cookies')}")
    elif "brave" in app_name and local:
        details.append(
            f"Cookie File: {os.path.join(local, r'BraveSoftware\Brave-Browser\User Data\Default\Network\Cookies')}")
    elif "firefox" in app_name and roaming:
        details.append(
            f"Profile Path: {os.path.join(roaming, r'Mozilla\Firefox\Profiles')}")
    elif "telegram" in app_name and roaming:
        details.append("Session Type: Telegram Desktop Session (tdata)")
        details.append(
            f"Data Path: {os.path.join(roaming, r'Telegram Desktop\tdata')}")

    if not details:
        details.append("No specific session details available.")

    return details


def show_details(event):
    selected_item = tree.selection()
    if not selected_item:
        return
    item = tree.item(selected_item)
    app_name = item['values'][0]

    # Terminal Dialog
    dialog = tk.Toplevel(root)
    dialog.title(f"Terminal - {app_name}")
    dialog.geometry("600x400")
    dialog.configure(bg="black")

    msg = f"Process: {app_name}\nStatus: Running\n\nDo you want to terminate this process?"
    lbl = tk.Label(dialog, text=msg, fg="#00ff00", bg="black",
                   font=("Consolas", 10), justify=tk.LEFT)
    lbl.pack(pady=10, padx=20, anchor="w")

    # Details List
    details_frame = tk.Frame(dialog, bg="black")
    details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

    tk.Label(details_frame, text="Associated Session Data / Resources:",
             fg="white", bg="black", font=("Consolas", 9, "bold")).pack(anchor="w")

    details_list = tk.Listbox(details_frame, bg="#1a1a1a", fg="#00ff00", font=(
        "Consolas", 9), height=8, bd=0, highlightthickness=0)
    details_list.pack(fill=tk.BOTH, expand=True, pady=5)

    for detail in get_associated_details(app_name):
        details_list.insert(tk.END, f"> {detail}")

    btn_frame = tk.Frame(dialog, bg="black")
    btn_frame.pack(pady=20)

    def kill_and_close():
        kill_process_by_name(app_name)
        dialog.destroy()
        # Remove from set and update tree
        if app_name in detected_apps:
            detected_apps.remove(app_name)
        update_tree()

    tk.Button(btn_frame, text="TERMINATE", command=kill_and_close, bg="red",
              fg="white", font=("Consolas", 10, "bold")).pack(side=tk.LEFT, padx=10)
    tk.Button(btn_frame, text="CANCEL", command=dialog.destroy, bg="gray",
              fg="white", font=("Consolas", 10)).pack(side=tk.LEFT, padx=10)


def on_closing():
    global running
    running = False
    root.destroy()


# GUI Setup
root = tk.Tk()
root.title("Auto Log Out Manager (Python)")
root.geometry("600x400")

# Treeview Frame
tree_frame = tk.Frame(root)
tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

# Treeview
columns = ("application", "website")
tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
tree.heading("application", text="Application")
tree.heading("website", text="Website / Detail")
tree.column("application", width=200)
tree.column("website", width=300)

# Scrollbar
scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscroll=scrollbar.set)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Bind Double Click
tree.bind("<Double-1>", show_details)

# Logout Button
logout_btn = tk.Button(root, text="LOG OUT ALL", command=perform_logout,
                       bg="red", fg="white", font=("Arial", 12, "bold"), height=2, width=20)
logout_btn.pack(pady=20)

# Start Monitor Thread
monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
monitor_thread.start()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
