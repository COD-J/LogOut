# LogOut

A Python application that keeps track of what apps you login to and helps you log out when you're done using your device.

## Features

- Track login sessions for different apps and services
- Record login/logout timestamps
- View all active sessions
- Logout from all apps at once
- Maintain session history

## Requirements

- Python 3.6 or higher
- No external dependencies (uses Python standard library only)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/Benni-JO/LogOut.git
cd LogOut
```

2. Make the script executable (optional):
```bash
chmod +x logout_tracker.py
```

## Usage

### Record a Login
Track when you log into an app:
```bash
python logout_tracker.py login <app_name>
```
Example:
```bash
python logout_tracker.py login Gmail
python logout_tracker.py login Facebook
python logout_tracker.py login Slack
```

### Logout from an App
Record logout from a specific app:
```bash
python logout_tracker.py logout <app_name>
```
Example:
```bash
python logout_tracker.py logout Gmail
```

### Logout from All Apps
Logout from all currently active sessions:
```bash
python logout_tracker.py logout-all
```

### List Active Sessions
View all apps you're currently logged into:
```bash
python logout_tracker.py list
```

### List All Sessions
View complete session history (active and inactive):
```bash
python logout_tracker.py list-all
```

### Remove a Session Record
Completely remove a session record:
```bash
python logout_tracker.py remove <app_name>
```

## How It Works

The application stores session data in a `sessions.json` file in the same directory. Each session includes:
- App name
- Login timestamp
- Device name
- Login status (active/inactive)
- Logout timestamp (when logged out)

## Example Workflow

```bash
# Start your day - login to apps
python logout_tracker.py login Gmail
python logout_tracker.py login Slack
python logout_tracker.py login GitHub

# Check what you're logged into
python logout_tracker.py list

# End of day - logout from everything
python logout_tracker.py logout-all
```

## Data Storage

Session data is stored locally in `sessions.json`. This file is automatically created when you record your first login and is excluded from git via `.gitignore`.

## Future Enhancements

- Integration with actual logout mechanisms for specific apps
- Browser session management
- Scheduled auto-logout
- Multi-device synchronization
- GUI interface

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is created as a learning exercise for Python development. 
