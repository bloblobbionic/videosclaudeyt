@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist venv (echo Primero abre instalar.bat & pause & exit /b 1)
if "%1"=="ventana" start "" cmd /c "timeout /t 4 >nul & start msedge --user-data-dir=%LOCALAPPDATA%\refugio24 --app=http://127.0.0.1:8024/ --window-size=560,1000 --autoplay-policy=no-user-gesture-required --disable-backgrounding-occluded-windows --disable-renderer-backgrounding --disable-background-timer-throttling"
start "" cmd /c "timeout /t 4 >nul & start http://127.0.0.1:8024/panel.html"
venv\Scripts\python refugio.py %2
pause
