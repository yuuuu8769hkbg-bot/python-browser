@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title PyBrowser Launcher

if not exist "%~dp0main.py" (
  echo [ERROR] main.py was not found.
  echo Please extract the COMPLETE project ZIP and run this BAT from the project folder.
  pause
  exit /b 1
)
if not exist "%~dp0requirements.txt" (
  echo [ERROR] requirements.txt is missing from the project folder.
  echo Please re-extract the corrected project ZIP. Do not copy the BAT file alone.
  pause
  exit /b 1
)
if exist "%~dp0dist\PyBrowser\PyBrowser.exe" (
  start "" "%~dp0dist\PyBrowser\PyBrowser.exe"
  exit /b 0
)
where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found.
  echo Install Python 3.11 or 3.12, or build the standalone EXE with GitHub Actions.
  pause
  exit /b 1
)
python -m pip install --upgrade pip
if errorlevel 1 (
  echo [ERROR] pip upgrade failed. Check your internet connection and Python installation.
  pause
  exit /b 1
)
python -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 (
  echo [ERROR] Dependency installation failed. Check the messages above.
  pause
  exit /b 1
)
python "%~dp0main.py"
if errorlevel 1 pause
