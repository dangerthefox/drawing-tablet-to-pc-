@echo off
cd /d "%~dp0"
"%~dp0DrawingTabletDevice.exe" --stop
taskkill /IM DrawingTabletReceiver.exe /F >nul 2>&1
