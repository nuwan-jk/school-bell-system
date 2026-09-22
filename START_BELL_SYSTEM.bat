@echo off
title School Bell & Announcement System
cd /d "%~dp0"

set "PYW=%~dp0python_portable\pythonw.exe"
set "PY=%~dp0python_portable\python.exe"

if exist "%PYW%" (
    start "" "%PYW%" main.py
    exit /b 0
)

if exist "%PY%" (
    "%PY%" main.py
    exit /b 0
)

echo ========================================================
echo  [ERROR] Portable Python runtime not found!
echo  Expected at: %~dp0python_portable\
echo ========================================================
echo  Please ensure the python_portable folder exists.
pause
exit /b 1
