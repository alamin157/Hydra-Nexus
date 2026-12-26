#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

echo "=== HYDRA NEXUS INSTALLER ==="

PYTHON="$(command -v python3 || command -v python)" || {
    echo "[ERROR] Python 3 not found."
    exit 1
}

"$PYTHON" --version
mkdir -p core modules config assets logs reports docs tests

"$PYTHON" -m py_compile main.py

chmod +x start.sh install.sh

echo "[PASS] Python detected"
echo "[PASS] Project directories ready"
echo "[PASS] Main GUI syntax valid"
echo "[PASS] Installation completed"
echo "Run the GUI using: ./start.sh"
