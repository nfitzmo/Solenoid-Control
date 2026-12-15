@echo off
REM ============================================================
REM  Build script: turns solenoid_controller.py into a standalone
REM  Windows .exe using PyInstaller.
REM
REM  Usage: put this .bat, solenoid_controller.py, and
REM  requirements.txt in the same folder, then double-click
REM  this file (or run it from a Command Prompt).
REM ============================================================

echo Installing/updating required packages...
pip install -r requirements.txt

echo.
echo Building SolenoidController.exe ...
pyinstaller --onefile --console --name SolenoidController solenoid_controller.py

echo.
echo ============================================================
echo Done! Your executable is at:
echo   dist\SolenoidController.exe
echo You can copy that single file anywhere and double-click it
echo to run the app - no Python installation needed on the
echo target machine.
echo ============================================================
pause
