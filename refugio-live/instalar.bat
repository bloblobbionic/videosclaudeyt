@echo off
setlocal
cd /d "%~dp0"
title Instalar Refugio 24
set "REG=%~dp0instalar-registro.txt"
set "PY=%~dp0python\tools\python.exe"
set "PYVER=3.13.17"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"
set "PYTHONUTF8=1"
echo Instalacion de Refugio 24 > "%REG%"
ver >> "%REG%"
echo Carpeta: "%~dp0" >> "%REG%"

if not exist "requisitos.txt" goto :sinzip
if not exist "web\index.html" goto :sinzip

echo [1/4] Python propio (no toca el que tengas instalado)
if exist "%PY%" goto :paquetes
curl -fL --retry 3 -o python.zip "https://api.nuget.org/v3-flatcontainer/python/%PYVER%/python.%PYVER%.nupkg" 2>> "%REG%"
if not "%errorlevel%"=="0" set "PASO=descargar Python" & goto :fallo
if not exist python mkdir python
tar -xf python.zip -C python 2>> "%REG%"
if not "%errorlevel%"=="0" set "PASO=descomprimir Python" & goto :fallo
del python.zip
if not exist "%PY%" set "PASO=descomprimir Python" & goto :fallo

:paquetes
echo [2/4] Programas necesarios (unos 70 MB, puede tardar unos minutos)
"%PY%" -m pip install --no-compile --disable-pip-version-check --no-warn-script-location --only-binary=:all: --find-links ruedas -r requisitos.txt >> "%REG%" 2>&1
if not "%errorlevel%"=="0" set "PASO=instalar los programas" & goto :fallo

echo [3/4] Voces (unos 550 MB, puede tardar unos minutos)
if not exist voces mkdir voces
call :voz davefx es_ES-davefx-medium
if not "%errorlevel%"=="0" set "PASO=descargar las voces" & goto :fallo
call :voz sharvard es_ES-sharvard-medium
if not "%errorlevel%"=="0" set "PASO=descargar las voces" & goto :fallo

"%PY%" voz.py

echo [4/4] Comprobando
"%PY%" comprobar.py >> "%REG%" 2>&1
if not "%errorlevel%"=="0" set "PASO=comprobar la instalacion" & goto :fallo

echo.
echo TODO LISTO. Abre demo.bat para probarlo.
echo OK >> "%REG%"
if not defined SINPAUSA pause
exit /b 0

:voz
if exist "voces\%2.onnx" exit /b 0
set "URL=https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/%1/medium/%2.onnx"
curl -fL --retry 3 -o "voces\%2.onnx.json" "%URL%.json" 2>> "%REG%"
if not "%errorlevel%"=="0" exit /b 1
curl -fL --retry 3 -o "voces\%2.tmp" "%URL%"
if not "%errorlevel%"=="0" exit /b 1
move /y "voces\%2.tmp" "voces\%2.onnx" > nul
exit /b 0

:sinzip
echo.
echo Faltan archivos. Si lo has abierto desde dentro del ZIP, cierralo,
echo haz clic derecho en el ZIP, "Extraer todo", y abre instalar.bat en la carpeta nueva.
if not defined SINPAUSA pause
exit /b 1

:fallo
echo Fallo en: %PASO% >> "%REG%"
echo.
echo NO SE HA PODIDO INSTALAR. Ha fallado: %PASO%
echo Se abre instalar-registro.txt: copialo entero y pegaselo a Claude.
if not defined SINPAUSA start "" notepad "%REG%"
if not defined SINPAUSA pause
exit /b 1
