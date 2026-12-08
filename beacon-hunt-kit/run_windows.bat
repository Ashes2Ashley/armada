@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 armada_dashboard.py
  exit /b %errorlevel%
)
where python >nul 2>nul
if %errorlevel%==0 (
  python armada_dashboard.py
  exit /b %errorlevel%
)
echo Python 3 was not found. Install Python 3 from https://www.python.org/downloads/windows/ and enable PATH, then run this file again.
pause
