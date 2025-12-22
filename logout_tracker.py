#!/usr/bin/env python3
"""
LogOut Tracker - A system to track and manage app login sessions
"""

import json
import sys
import datetime
import platform
from pathlib import Path


class LogoutTracker:
    """Manages login/logout tracking for various apps and services"""
    
    def __init__(self, data_file='sessions.json'):
        """Initialize the tracker with a data file"""
        self.data_file = Path(data_file)
        self.sessions = self._load_sessions()
    
    def _load_sessions(self):
        """Load existing sessions from file"""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"Warning: Session file {self.data_file} is corrupted. Starting with empty sessions.", file=sys.stderr)
                return {}
        return {}
    
    def _save_sessions(self):
        """Save sessions to file"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.sessions, f, indent=2)
        except (IOError, OSError) as e:
            print(f"Error saving sessions: {e}", file=sys.stderr)
            raise
    
    def _preserve_session_history(self, app_name):
        """Archive previous session data to history"""
        # Keep history by creating a history list if needed
        if 'history' not in self.sessions[app_name]:
            self.sessions[app_name]['history'] = []
        # Archive the old session (excluding history)
        old_session = self.sessions[app_name].copy()
        if 'history' in old_session:
            del old_session['history']
        self.sessions[app_name]['history'].append(old_session)
    
    def _should_preserve_previous_session(self, app_name):
        """Check if previous session should be preserved"""
        return (app_name in self.sessions and
                not self.sessions[app_name].get('logged_in', False) and 
                'login_time' in self.sessions[app_name])
    
    def login(self, app_name):
        """Record a login to an app"""
        timestamp = datetime.datetime.now().isoformat()
        
        # Initialize session if it doesn't exist
        if app_name not in self.sessions:
            self.sessions[app_name] = {'history': []}
        
        # Preserve previous session data if it exists and is logged out
        if self._should_preserve_previous_session(app_name):
            self._preserve_session_history(app_name)
        
        # Update current session
        self.sessions[app_name].update({
            'logged_in': True,
            'login_time': timestamp,
            'device': platform.node()
        })
        self._save_sessions()
        return f"Logged into {app_name} at {timestamp}"
    
    def logout(self, app_name):
        """Record a logout from an app"""
        if app_name in self.sessions:
            if self.sessions[app_name].get('logged_in', False):
                timestamp = datetime.datetime.now().isoformat()
                self.sessions[app_name]['logged_in'] = False
                self.sessions[app_name]['logout_time'] = timestamp
                self._save_sessions()
                return f"Logged out of {app_name} at {timestamp}"
            else:
                return f"{app_name} is already logged out"
        else:
            return f"No active session found for {app_name}"
    
    def logout_all(self):
        """Logout from all active sessions"""
        logged_out = []
        timestamp = datetime.datetime.now().isoformat()
        
        for app_name, session in self.sessions.items():
            if session.get('logged_in', False):
                session['logged_in'] = False
                session['logout_time'] = timestamp
                logged_out.append(app_name)
        
        # Save once after all updates
        if logged_out:
            self._save_sessions()
            return f"Logged out of: {', '.join(logged_out)}"
        else:
            return "No active sessions to logout from"
    
    def list_active_sessions(self):
        """List all active sessions"""
        active = []
        for app_name, session in self.sessions.items():
            if session.get('logged_in', False):
                active.append({
                    'app': app_name,
                    'login_time': session.get('login_time', 'unknown'),
                    'device': session.get('device', 'unknown')
                })
        return active
    
    def list_all_sessions(self):
        """List all sessions (active and inactive)"""
        return self.sessions
    
    def remove_session(self, app_name):
        """Remove a session record completely"""
        if app_name in self.sessions:
            del self.sessions[app_name]
            self._save_sessions()
            return f"Removed session record for {app_name}"
        else:
            return f"No session record found for {app_name}"


def main():
    """Main CLI interface"""
    tracker = LogoutTracker()
    
    if len(sys.argv) < 2:
        print("LogOut Tracker - Track and manage your app login sessions")
        print("\nUsage:")
        print("  python logout_tracker.py login <app_name>    - Record login to an app")
        print("  python logout_tracker.py logout <app_name>   - Logout from an app")
        print("  python logout_tracker.py logout-all          - Logout from all apps")
        print("  python logout_tracker.py list                - List active sessions")
        print("  python logout_tracker.py list-all            - List all sessions")
        print("  python logout_tracker.py remove <app_name>   - Remove session record")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == 'login':
        if len(sys.argv) < 3:
            print("Error: Please provide an app name")
            sys.exit(1)
        app_name = sys.argv[2]
        print(tracker.login(app_name))
    
    elif command == 'logout':
        if len(sys.argv) < 3:
            print("Error: Please provide an app name")
            sys.exit(1)
        app_name = sys.argv[2]
        print(tracker.logout(app_name))
    
    elif command == 'logout-all':
        print(tracker.logout_all())
    
    elif command == 'list':
        active = tracker.list_active_sessions()
        if active:
            print("Active Sessions:")
            for session in active:
                print(f"  - {session['app']}")
                print(f"    Login Time: {session['login_time']}")
                print(f"    Device: {session['device']}")
        else:
            print("No active sessions")
    
    elif command == 'list-all':
        sessions = tracker.list_all_sessions()
        if sessions:
            print("All Sessions:")
            for app_name, session in sessions.items():
                status = "ACTIVE" if session.get('logged_in', False) else "INACTIVE"
                print(f"  - {app_name} [{status}]")
                print(f"    Login Time: {session.get('login_time', 'unknown')}")
                if not session.get('logged_in', False) and 'logout_time' in session:
                    print(f"    Logout Time: {session['logout_time']}")
        else:
            print("No sessions recorded")
    
    elif command == 'remove':
        if len(sys.argv) < 3:
            print("Error: Please provide an app name")
            sys.exit(1)
        app_name = sys.argv[2]
        print(tracker.remove_session(app_name))
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == '__main__':
    main()
