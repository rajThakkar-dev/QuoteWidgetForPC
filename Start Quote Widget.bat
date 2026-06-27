@echo off
REM Launches the Quote Widget without showing a console window.
cd /d "%~dp0"
start "" pythonw.exe quote_widget.py
