@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 smart_aroll.py maw launch
) else (
    python smart_aroll.py maw launch
)
if errorlevel 1 pause
