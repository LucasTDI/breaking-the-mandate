@echo off
rem Runs one hand trial: trial H01
rem Finds Python 3.12 (not on PATH on this computer) and runs from the project folder.
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PY%" (
  echo Python 3.12 was not found at %PY%
  exit /b 1
)
"%PY%" -m pilot.hand_helper %*
