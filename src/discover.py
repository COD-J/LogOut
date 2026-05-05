import os
import json
import gc
from datetime import datetime
from config import OS, IS_WINDOWS, IS_LINUX, CACHE_FILE, get_process_names

def find_chromium_profiles(user_data_root):
    profiles = []
    if not os.path.isdir(user_data_root):
        return profiles
    for item in os.listdir(user_data_root):
        path = os.path.join(user_data_root, item)
        if os.path.isdir(path):
            if item == 'Default' or item.startswith('Profile '):
                profiles.append(path)
            elif os.path.exists(os.path.join(path, 'Preferences')):
                profiles.append(path)
    return profiles

def find_firefox_profiles(user_data_root):
    profiles = []
    if not os.path.isdir(user_data_root):
        return profiles
    for item in os.listdir(user_data_root):
        path = os.path.join(user_data_root, item)
        if os.path.isdir(path) and (item.endswith('.default') or item.endswith('.default-release')):
            profiles.append(path)
    return profiles

def get_browser_data():
    browsers = {
        "chrome": {"found": False, "user_data_root": "", "profiles": [], "process_names": get_process_names("chrome")},
        "chromium": {"found": False, "user_data_root": "", "profiles": [], "process_names": get_process_names("chromium")},
        "edge": {"found": False, "user_data_root": "", "profiles": [], "process_names": get_process_names("edge")},
        "firefox": {"found": False, "user_data_root": "", "profiles": [], "process_names": get_process_names("firefox")},
        "brave": {"found": False, "user_data_root": "", "profiles": [], "process_names": get_process_names("brave")},
    }
    
    if IS_WINDOWS:
        local_appdata = os.environ.get('LOCALAPPDATA', '')
        roaming_appdata = os.environ.get('APPDATA', '')
        paths = {
            "chrome": os.path.join(local_appdata, r"Google\Chrome\User Data"),
            "edge": os.path.join(local_appdata, r"Microsoft\Edge\User Data"),
            "brave": os.path.join(local_appdata, r"BraveSoftware\Brave-Browser\User Data"),
            "firefox": os.path.join(roaming_appdata, r"Mozilla\Firefox\Profiles")
        }
        for b, root in paths.items():
            if os.path.isdir(root):
                browsers[b]["found"] = True
                browsers[b]["user_data_root"] = root
                if b == "firefox":
                    browsers[b]["profiles"] = find_firefox_profiles(root)
                else:
                    browsers[b]["profiles"] = find_chromium_profiles(root)

    elif IS_LINUX:
        home = os.path.expanduser("~")
        linux_paths = {
            "chrome": [
                os.path.join(home, ".config/google-chrome"),
                os.path.join(home, "snap/google-chrome/current/.config/google-chrome"),
                os.path.join(home, ".var/app/com.google.Chrome/config/google-chrome")
            ],
            "chromium": [
                os.path.join(home, ".config/chromium"),
                os.path.join(home, "snap/chromium/current/.config/chromium")
            ],
            "edge": [os.path.join(home, ".config/microsoft-edge")],
            "brave": [os.path.join(home, ".config/BraveSoftware/Brave-Browser")],
            "firefox": [os.path.join(home, ".mozilla/firefox")]
        }

        for b, roots in linux_paths.items():
            for root in roots:
                if os.path.isdir(root):
                    browsers[b]["found"] = True
                    browsers[b]["user_data_root"] = root
                    if b == "firefox":
                        browsers[b]["profiles"].extend(find_firefox_profiles(root))
                    else:
                        browsers[b]["profiles"].extend(find_chromium_profiles(root))
                    break # Stop looking once one root is found and parsed
                    
    return browsers

def discover_and_cache():
    data = {
        "generated_at": datetime.now().isoformat(),
        "os": OS.lower(),
        "browsers": get_browser_data()
    }
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return data

if __name__ == "__main__":
    discover_and_cache()
