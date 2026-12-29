@echo off
setlocal
if not exist "%~dp0.venv\Scripts\pythonw.exe" (
    echo Once Kur.bat dosyasini calistirin.
    pause
    exit /b 1
)
start "" /d "%~dp0." "%~dp0.venv\Scripts\pythonw.exe" -B "%~dp0app.py"
