#!/bin/bash
# One-time setup: native arm64 venv with mlx-whisper, plus ffmpeg.
# The shell may run under Rosetta (x86_64), so everything is forced to arm64 —
# mlx only installs/runs on arm64.
set -e
VENV="${KLMS_TX_VENV:-$HOME/.klms-transcript-venv}"
PY="${PYTHON:-/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12}"
[ -x "$PY" ] || PY=python3
if [ ! -x "$VENV/bin/python" ] || ! arch -arm64 "$VENV/bin/python" -c "import mlx_whisper" 2>/dev/null; then
  rm -rf "$VENV"
  arch -arm64 "$PY" -m venv "$VENV"
  arch -arm64 "$VENV/bin/pip" install -q mlx-whisper
fi
[ -x /opt/homebrew/bin/ffmpeg ] || arch -arm64 /opt/homebrew/bin/brew install ffmpeg
echo "ready: $VENV"
