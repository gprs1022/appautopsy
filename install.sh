#!/usr/bin/env bash
# AppAutopsy 1-Click Installer for macOS & Linux
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/gprs1022/appautopsy/main/install.sh | bash

set -euo pipefail

echo "=========================================="
echo "         AppAutopsy Plugin Installer         "
echo "  Application Intelligence for Antigravity"
echo "=========================================="

PLUGINS_DIR="${HOME}/.gemini/config/plugins"
TARGET_DIR="${PLUGINS_DIR}/appautopsy"
REPO_URL="https://github.com/gprs1022/appautopsy.git"

mkdir -p "${PLUGINS_DIR}"

if [ -d "${TARGET_DIR}/.git" ]; then
    echo "Updating existing AppAutopsy installation..."
    git -C "${TARGET_DIR}" pull --rebase
else
    if [ -d "${TARGET_DIR}" ]; then
        rm -rf "${TARGET_DIR}"
    fi
    echo "Cloning AppAutopsy into Antigravity plugins directory..."
    git clone "${REPO_URL}" "${TARGET_DIR}"
fi

chmod +x "${TARGET_DIR}/scripts/android-discover.sh"
chmod +x "${TARGET_DIR}/skills/appautopsy/scripts/android-discover.sh"
chmod +x "${TARGET_DIR}/skills/appautopsy-discover/scripts/android-discover.sh"

if command -v adb >/dev/null 2>&1; then
    echo "[OK] Android Debug Bridge (adb) found."
else
    echo "[INFO] adb was not found on your PATH."
    echo "       Install Android Platform Tools to enable live device inspection."
fi

echo ""
echo "Installation Complete! 🎉"
echo "AppAutopsy is now active in Antigravity."
echo ""
echo "Available Slash Commands:"
echo "  /appautopsy          - Full end-to-end application intelligence teardown"
echo "  /appautopsy-discover - Enumerate 3rd-party apps & APKs on connected devices"
echo "  /appautopsy-compare  - Side-by-side competitive matrix and UX teardown"
echo "  /appautopsy-blueprint - Generate product thesis, MVP roadmap & economics"
