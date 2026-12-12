@echo off
cd /d "%~dp0"
start "" "%~dp0DrawingTabletReceiver.exe" --monitor 2 --fps 30 --quality 70
