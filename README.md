# 🔒 LogOut

One click to log out of everything. LogOut closes your apps and wipes their saved sessions, so nothing is left behind for the next person on a public or shared computer.

## ✨ Features

- **One-click logout** from browsers, desktop apps and accounts
- **Supported apps:** Chrome, Brave, Firefox, Edge, Telegram Desktop, Discord, Steam and Spotify, with a modular design that makes adding more easy
- **Process killer:** safely closes running apps before cleaning up
- **Session wiper:** clears saved logins and session data
- **Desktop GUI** with real-time feedback as each app is logged out
- **Installers:** Windows standalone executable / MSI and a Debian (.deb) package

## 🧱 Tech stack

- Python (see `requirements.txt`)
- Desktop GUI (`src/`, `views/`, `style/`)
- Packaging: Windows build scripts, `build_debian.sh` and FreeDesktop integration

## 🚀 Run from source

```
pip install -r requirements.txt
python src/main.py
```

Packaging steps are in [packaging_README.md](packaging_README.md).

## ⚠️ Note

LogOut closes apps and deletes saved sessions. Save your work before running it.

## 👤 Author

Built by [Eyobed Tsegaye](https://github.com/COD-J) while learning Python.

