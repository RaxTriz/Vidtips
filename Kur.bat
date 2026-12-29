@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto packages

py -3.13 -c "import tkinter" >nul 2>&1
if not errorlevel 1 (
    py -3.13 -m venv ".venv"
    if errorlevel 1 goto fail
    goto packages
)
python -c "import sys, tkinter; sys.exit(not ((3,11) <= sys.version_info[:2] <= (3,13)))" >nul 2>&1
if errorlevel 1 (
    echo Python 3.11 - 3.13 ve Tkinter gerekiyor. README.md dosyasina bakin.
    goto fail
)
python -m venv ".venv"
if errorlevel 1 goto fail

:packages
".venv\Scripts\python.exe" -m pip install --upgrade -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -B -c "import tkinter, faster_whisper, yt_dlp"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -B -c "from engine import find_tool; raise SystemExit(not all(find_tool(n) for n in ('ffmpeg','ffprobe')))"
if errorlevel 1 echo FFmpeg ve FFprobe eksik. README.md dosyasina bakin.
echo Python paketleri hazir. Baslat.bat ile uygulamayi acabilirsiniz.
pause
exit /b 0

:fail
echo Kurulum tamamlanamadi. Yukaridaki hatayi ve README.md dosyasini kontrol edin.
pause
exit /b 1
