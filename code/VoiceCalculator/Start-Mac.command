#!/bin/bash
set -e
cd "$(dirname "$0")"
if [ -x .venv-voice/bin/python ]; then exec python3 VoiceCalculator.py; fi
if ! command -v python3.13 >/dev/null; then
  echo "Install Python 3.13 from python.org for Mic. Starting in typing and dictation mode."
  exec python3 VoiceCalculator.py
fi
venv="$HOME/Library/Caches/EGR10Calculator/py313"
python3.13 -m venv "$venv"
if ! "$venv/bin/python" -c 'import pocketsphinx, sounddevice, faster_whisper' 2>/dev/null; then
  "$venv/bin/python" -m pip install --only-binary=:all: -r requirements.txt || echo "Mic setup failed. Typing is still available."
fi
exec "$venv/bin/python" VoiceCalculator.py
