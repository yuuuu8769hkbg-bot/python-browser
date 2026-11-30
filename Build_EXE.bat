@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean --windowed --onedir --name PyBrowser --paths "%CD%" --hidden-import pybrowser --hidden-import pybrowser.browser --hidden-import pybrowser.database --hidden-import pybrowser.network --collect-all PyQt6 --collect-all PyQt6.QtWebEngineCore --collect-all PyQt6.QtWebEngineWidgets main.py
if errorlevel 1 (echo [ERROR] Build failed.& pause & exit /b 1)
echo Build complete: dist\PyBrowser\PyBrowser.exe
pause
