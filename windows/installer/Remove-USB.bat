@echo off
set "ADB=%~dp0platform-tools\adb.exe"
if exist "%ADB%" (
  "%ADB%" reverse --remove tcp:8765
  "%ADB%" reverse --remove tcp:8766
)
echo USB forwarding removed.
pause
