@echo off
setlocal
set "ADB=%~dp0platform-tools\adb.exe"
if not exist "%ADB%" (
  echo Android platform-tools are missing. Reinstall Drawing Tablet.
  pause
  exit /b 1
)
"%ADB%" start-server
echo.
echo Make sure USB debugging is enabled and this PC is authorized on the tablet.
"%ADB%" devices
echo.
"%ADB%" reverse tcp:8765 tcp:8765
if errorlevel 1 (
  echo Failed to forward touch input. Check the USB debugging authorization prompt.
  pause
  exit /b 1
)
"%ADB%" reverse tcp:8766 tcp:8766
if errorlevel 1 (
  echo Failed to forward screen streaming.
  pause
  exit /b 1
)
echo.
echo USB transport is ready. In the Android app select USB (ADB) and tap CONNECT.
pause
