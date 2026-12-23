@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul || (echo Falta Python. Instala Python 3.13 desde https://www.python.org/downloads/ y vuelve a abrir este archivo. & pause & exit /b 1)
if not exist venv py -3 -m venv venv || (pause & exit /b 1)
venv\Scripts\python -m pip install -r requisitos.txt || (echo Ha fallado la instalacion. & pause & exit /b 1)
if not exist voces mkdir voces
set B=https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES
call :voz davefx/medium/es_ES-davefx-medium es_ES-davefx-medium || (pause & exit /b 1)
call :voz sharvard/medium/es_ES-sharvard-medium es_ES-sharvard-medium || (pause & exit /b 1)
echo.
echo Todo listo. Abre demo.bat para probarlo sin TikTok.
pause
exit /b 0
:voz
if exist "voces\%2.onnx" exit /b 0
echo Descargando voz %2 ...
curl -fL -o "voces\%2.onnx.json" "%B%/%1.onnx.json" || exit /b 1
curl -fL -o "voces\%2.tmp" "%B%/%1.onnx" || exit /b 1
move /y "voces\%2.tmp" "voces\%2.onnx" >nul
exit /b 0
