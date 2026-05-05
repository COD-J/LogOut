Packaging instructions

Windows (on Windows machine):

1. Install Python 3.10+ and pip.
2. Install Inno Setup 6.
3. Place a proper `assets\icon.ico` file (256x256) and ensure `src\main.py` is the GUI entry.
4. Run `build\build_windows.bat` as administrator to produce `dist\LogOut.exe`.
5. Run Inno Setup compiler:
   "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer\logout_setup.iss

Linux (on Debian/Ubuntu machine):

1. Install Python 3.10+, pip, and `dpkg-deb` (sudo apt install dpkg-dev).
2. Place a proper `assets/icon.png` file (256x256).
3. Run `bash build/build_linux.sh` to produce `dist/logout`.
4. Optionally enable the Debian packaging steps in the script to build a `.deb` file.

Notes:

- PyInstaller will bundle Python and dependencies; no runtime pip required for users.
- Do NOT attempt to build Windows installer on Linux or vice-versa.
