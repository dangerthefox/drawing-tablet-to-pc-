@echo off
cd /d "%~dp0"
start "Drawing Tablet Receiver" "%~dp0DrawingTabletReceiver.exe" --monitor superdisplay --input-monitor superdisplay --fps 30 --quality 70
