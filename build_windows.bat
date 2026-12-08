@echo off
cd /d "%~dp0"
echo ========================================
echo      ISHAN VOICE STUDIO BUILD
echo ========================================
py -3 -m pip install --upgrade pip
if errorlevel 1 goto error
py -3 -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto error
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --name ISHAN_VOICE_STUDIO --icon app_icon.ico --collect-all sounddevice --collect-all soundfile main.py
if errorlevel 1 goto error
echo.
echo BUILD SUCCESS! EXE: dist\ISHAN_VOICE_STUDIO.exe
pause
exit /b 0
:error
echo.
echo BUILD FAILED. Please take a screenshot of this window.
pause
exit /b 1
