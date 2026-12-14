@echo off
cd /d "%~dp0"
py -3.13 -m venv .venv-win
if errorlevel 1 goto fallback
.venv-win\Scripts\python.exe -c "import pocketsphinx, sounddevice, faster_whisper, tkwebview2" 2>nul
if errorlevel 1 .venv-win\Scripts\python.exe -m pip install -r requirements.txt
.venv-win\Scripts\python.exe VoiceCalculator.py
if errorlevel 1 pause
exit /b
:fallback
echo Install Python 3.13 with the Python launcher for Mic. Trying typing and dictation mode.
python VoiceCalculator.py
if errorlevel 1 pause
