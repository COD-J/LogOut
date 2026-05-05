#!/bin/bash
# Build script for Debian package (run on Linux: Ubuntu, Debian, Kali)
set -e

VERSION="1.0.0"
ARCH="amd64"
PKG_NAME="logout_${VERSION}_${ARCH}"
PKG_DIR="deb_build/${PKG_NAME}"

echo "[build_debian] Starting build..."

# Step 1: Freeze with PyInstaller
echo "[build_debian] Running PyInstaller..."
python3 -m pip install --quiet pyinstaller psutil 2>/dev/null || true
pyinstaller \
  --noconfirm \
  --onefile \
  --windowed \
  --icon=assets/icon.png \
  --name=logout \
  --add-data="assets:assets" \
  src/main.py

echo "[build_debian] Binary ready at dist/logout"

# Step 2: Create .deb structure
echo "[build_debian] Building .deb package..."
mkdir -p "${PKG_DIR}/DEBIAN"
mkdir -p "${PKG_DIR}/usr/bin"
mkdir -p "${PKG_DIR}/usr/share/applications"
mkdir -p "${PKG_DIR}/usr/share/icons/hicolor/256x256/apps"
mkdir -p "${PKG_DIR}/usr/share/doc/logout"

# Copy binary
cp dist/logout "${PKG_DIR}/usr/bin/logout"
chmod 755 "${PKG_DIR}/usr/bin/logout"

# Copy icon
cp assets/icon.png "${PKG_DIR}/usr/share/icons/hicolor/256x256/apps/logout.png"

# Write DEBIAN/control
cat > "${PKG_DIR}/DEBIAN/control" << EOF
Package: logout
Version: ${VERSION}
Architecture: ${ARCH}
Maintainer: LogOut Author <author@example.com>
Description: LogOut — Privacy Session Wiper
 Kills tracked apps and wipes all browser session data so the next
 person to use this machine finds no cookies, no login tokens,
 and no saved sessions.
Depends: libgtk-3-0, libglib2.0-0
EOF

# Write .desktop file
cat > "${PKG_DIR}/usr/share/applications/logout.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=LogOut
Comment=Wipe browser sessions and log out of everything
Exec=/usr/bin/logout
Icon=logout
Categories=Security;Utility;
Terminal=false
StartupNotify=true
EOF

# Write postinst script
cat > "${PKG_DIR}/DEBIAN/postinst" << 'SCRIPTEOF'
#!/bin/bash
set -e
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -f /usr/share/icons/hicolor 2>/dev/null || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database /usr/share/applications 2>/dev/null || true
fi
SCRIPTEOF
chmod 755 "${PKG_DIR}/DEBIAN/postinst"

# Step 3: Build the .deb
echo "[build_debian] Running dpkg-deb..."
dpkg-deb --build "${PKG_DIR}" .

DEB_FILE="${PKG_NAME}.deb"
echo "[build_debian] Done! Package: ${DEB_FILE}"
echo "[build_debian] Install with: sudo dpkg -i ${DEB_FILE}"
