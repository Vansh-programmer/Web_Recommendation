#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$ROOT_DIR/venv"
PYTHON_BIN="$VENV_DIR/bin/python"
PIP_BIN="$VENV_DIR/bin/pip"

cd "$ROOT_DIR"

echo "PC Recommendation System bootstrap"

echo "[1/4] Creating virtual environment (if missing)"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi

echo "[2/4] Installing Python dependencies"
"$PIP_BIN" install -r requirements.txt

echo "[3/4] Running database setup"
"$PYTHON_BIN" setup_db.py

echo "[4/4] Starting Flask app at http://127.0.0.1:3000"
"$PYTHON_BIN" app.py
