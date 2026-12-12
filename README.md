# Drawing Tablet to PC

Use an Android tablet as a companion client for a Windows extended display, with drawing input.

## Architecture

- **SuperDisplay Windows driver** creates the extended virtual monitor. Drawing Tablet does not install, replace, or communicate with SuperDisplay's private server protocol.
- **Drawing Tablet Windows receiver** discovers the SuperDisplay monitor by its Windows display-device name, captures it with MSS, and streams JPEG frames to Android over TCP.
- **Drawing Tablet Android app** displays the incoming frames and sends normalized touch events back to the PC.
- Pen events are injected as Windows synthetic pen pointer events when supported, with mouse fallback.
- USB uses bundled ADB reverse forwarding; Wi-Fi uses direct TCP on the local network.

## Target tablet

- Samsung Galaxy Tab A 10.1 (2016), SM-T580
- Android 8.1.0 / API 27
- 1200 × 1920 display

## Important hardware limitation

The SM-T580 does not contain an active S Pen digitizer. The app can forward Android touch pressure values and Windows can receive synthetic pen events, but finger/capacitive-stylus pressure is not genuine active-pen pressure. Tilt, hover, and real pen buttons are not available from this tablet.

## Requirements

1. Install SuperDisplay on the Windows PC, including its Windows driver.
2. Enable/connect its virtual display so it appears in Windows Display Settings as an extended display.
3. Install the Drawing Tablet Windows setup and the companion APK.
4. Keep the SuperDisplay virtual monitor enabled while using the client.

The receiver searches for a display whose Windows device label contains "SuperDisplay". It does not assume a fixed monitor number. If discovery fails, check that the SuperDisplay virtual monitor is enabled and restart the receiver.

## Build the Windows setup EXE

1. Open the repository's Actions tab.
2. Select **Build Drawing Tablet Windows Installer**.
3. Choose **Run workflow**.
4. Download the **DrawingTablet-Setup** artifact after the workflow succeeds.

The Windows workflow builds the Python receiver EXE, bundles ADB platform-tools, and compiles the Inno Setup installer. It does not build or install a Drawing Tablet display driver, enable test-signing, or require Secure Boot changes.

## Install and connect

1. Install SuperDisplay and enable its virtual monitor first.
2. Run DrawingTablet-Setup.exe as Administrator.
3. Install the Android APK on the tablet.
4. Start **Drawing Tablet** from the Start Menu.
5. For USB, connect the tablet, enable USB debugging, authorize the PC, and run **Setup USB** from the Start Menu. In the Android app choose USB (ADB).
6. For Wi-Fi, put both devices on the same private network, start the receiver, enter the PC's IPv4 address in the app, and choose Wi-Fi.

Ports:
- TCP 8765 — tablet touch/pen input.
- TCP 8766 — SuperDisplay monitor stream.

The installer adds inbound Windows Firewall rules for these ports on Private networks only.

## Android app build

The Android app source is in android/app. It targets API 27 and supports Android 6.0+ (minimum API 23). To build the APK, open Actions, select Android Debug APK, run the workflow, and download the drawing-tablet-debug-apk artifact. APK builds should be performed through GitHub Actions.

## Current development status

This integration captures the SuperDisplay virtual monitor and transports its image independently to our Android app. It does not reuse SuperDisplay's proprietary streaming protocol. The current image transport is JPEG over TCP; smoothness depends on monitor resolution, network quality, capture speed, and encoding load. The target PC and tablet still need a real end-to-end test.

## Project layout

- android/app — Android companion client.
- windows/receiver.py — touch receiver and display streamer.
- windows/display_server.py — SuperDisplay monitor capture and JPEG transport.
- windows/monitor_target.py — Windows display-name discovery.
- windows/input_handler.py — synthetic pen input and mouse fallback.
- windows/installer — Windows setup and USB/network scripts.
- .github/workflows/windows-installer.yml — Windows setup build.
