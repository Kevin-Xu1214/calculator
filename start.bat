@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>&1
if not errorlevel 1 (
    py -3 calculator.py
    if errorlevel 1 pause
    goto :finish
)

python calculator.py
if errorlevel 1 pause

:finish
endlocal
