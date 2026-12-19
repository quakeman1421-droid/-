@echo off
chcp 65001 >nul
setlocal
title NEON VOICE PRO - Local Windows Build
where python >nul 2>nul
if errorlevel 1 (
  echo Install Python 3.11 x64 and enable Add Python to PATH.
  pause
  exit /b 1
)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --windowed --onefile --name NeonVoicePro app.py
if errorlevel 1 (
  echo Build failed. Please share the error output.
) else (
  echo Build complete: dist\NeonVoicePro.exe
)
pause
