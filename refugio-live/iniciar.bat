@echo off
setlocal
cd /d "%~dp0"
title Refugio 24
set "PY=%~dp0python\tools\python.exe"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"
set "PYTHONUTF8=1"
if not exist "%PY%" goto :falta
set "VENTANA="
set "DEMO="
for %%a in (%*) do if "%%a"=="ventana" set "VENTANA=--ventana"
for %%a in (%*) do if "%%a"=="demo" set "DEMO=--demo"
"%PY%" refugio.py --abrir %VENTANA% %DEMO%
echo.
echo El programa se ha cerrado.
if not defined SINPAUSA pause
exit /b
:falta
echo Primero abre instalar.bat y espera a que ponga TODO LISTO.
if not defined SINPAUSA pause
exit /b 1
