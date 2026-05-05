import psutil
import time
import logging
from config import IS_WINDOWS, IS_LINUX

def kill_processes(tracked_apps, process_map):
    result = {
        "killed": [],
        "timed_out": [],
        "not_running": []
    }
    
    # tracked_apps like "chrome", "firefox", "telegram"
    # process_map gives the list of specific exe/bin names for those apps
    target_names = {}
    for app in tracked_apps:
        for name in process_map.get(app, []):
            target_names[name.lower()] = app

    killed_pids = set()
    found_apps = set()
    
    # Send kill signal
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            name = proc.info['name'].lower()
            if name in target_names:
                app_key = target_names[name]
                found_apps.add(app_key)
                
                if IS_WINDOWS:
                    proc.kill()
                elif IS_LINUX:
                    proc.terminate()
                killed_pids.add(proc.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
            
    for app in tracked_apps:
        if app not in found_apps:
            result["not_running"].append(app)
            
    if not killed_pids:
        return result
        
    # Wait for killed processes to die (up to 15s)
    timeout = 15.0
    start_time = time.time()
    
    if IS_LINUX:
        # Give term some time
        time.sleep(2)
        # Escalate to kill if still alive
        for pid in list(killed_pids):
            try:
                proc = psutil.Process(pid)
                if proc.is_running():
                    proc.kill()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                killed_pids.discard(pid)
                
    while killed_pids and (time.time() - start_time) < timeout:
        for pid in list(killed_pids):
            try:
                proc = psutil.Process(pid)
                if not proc.is_running():
                    killed_pids.remove(pid)
            except psutil.NoSuchProcess:
                killed_pids.remove(pid)
        if killed_pids:
            time.sleep(0.4)
            
    # Group results
    for pid in list(killed_pids):
        try:
            proc = psutil.Process(pid)
            name = proc.name().lower()
            if name in target_names:
                app_key = target_names[name]
                if app_key not in result["timed_out"]:
                    result["timed_out"].append(app_key)
        except psutil.NoSuchProcess:
            pass

    for app in found_apps:
        if app not in result["timed_out"]:
            result["killed"].append(app)
            
    return result

if __name__ == "__main__":
    from config import PROCESS_NAMES, OS
    print(kill_processes(["chrome"], PROCESS_NAMES[OS]))
