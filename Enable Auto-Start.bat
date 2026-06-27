@echo off
REM Adds "Start Quote Widget.bat" to your Windows Startup folder so the
REM quote widget launches automatically every time you log in.

set "TARGET=%~dp0Start Quote Widget.bat"
set "STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "SHORTCUT=%STARTUP_FOLDER%\Quote Widget.lnk"

powershell -NoProfile -Command ^
  "$s = (New-Object -COM WScript.Shell).CreateShortcut('%SHORTCUT%'); " ^
  "$s.TargetPath = '%TARGET%'; " ^
  "$s.WorkingDirectory = '%~dp0'; " ^
  "$s.WindowStyle = 7; " ^
  "$s.Save()"

echo.
echo Done! A shortcut was added to your Startup folder:
echo %SHORTCUT%
echo The Quote Widget will now launch automatically when you log in to Windows.
echo.
pause
