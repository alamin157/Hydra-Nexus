#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

PYTHON="$(command -v python3 || command -v python)" || {
    echo "[ERROR] Python 3 not found"
    exit 1
}

if [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
    echo "[ERROR] Start KeX/Desktop first"
    exit 1
fi

exec "$PYTHON" main.py
