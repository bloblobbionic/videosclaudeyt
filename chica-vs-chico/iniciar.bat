@echo off
setlocal
cd /d "%~dp0"
title Chica vs Chico
set "PY=%~dp0python\tools\python.exe"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"
set "PYTHONUTF8=1"
if not exist "%PY%" goto :falta
"%PY%" directo.py --abrir %*
echo.
echo El programa se ha cerrado.
pause
exit /b
:falta
echo Primero abre instalar.bat y espera a que ponga TODO LISTO.
pause
exit /b 1
