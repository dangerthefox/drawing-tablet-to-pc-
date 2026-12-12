# Drawing Tablet to PC

Turn an Android tablet into a Windows extended display with drawing input.

## Target device

- Samsung Galaxy Tab A 10.1 (2016), SM-T580
- Android 8.1.0 / API 27
- 1200 × 1920 display

## Current implementation

- Android app with DRAW and PC SCREEN modes.
- USB transport through bundled Android Debug Bridge (ADB) reverse forwarding.
- Wi-Fi transport over the local network.
- Windows IddCx indirect display driver foundation; it enumerates one portrait virtual monitor with 1200 × 1920 preferred mode.
- Windows receiver streams the virtual monitor to Android over TCP using length-prefixed JPEG frames.
- Windows receiver injects synthetic Windows pen pointer events when supported, with mouse fallback.
- Installer build workflow packages the receiver, device helper, driver package, ADB platform-tools, firewall rules, and setup shortcuts.

## Important hardware limitation

The SM-T580 does not contain an active S Pen digitizer. The app can forward Android touch pressure values and Windows can receive synthetic pen events, but finger/capacitive-stylus pressure is not genuine active-pen pressure. Tilt, hover, and real pen buttons are not available from this tablet.

## Windows driver signing

The installer workflow creates a development test-signed driver package. Windows test-signing mode is optional in the installer and requires Secure Boot to be disabled and a restart. This is not suitable for public distribution. A production installer requires Microsoft-approved driver signing (attestation or WHQL) and a production certificate/account.

Do not enable test-signing unless you understand the security implications. The installer does not disable Secure Boot automatically and does not change test-signing mode during uninstall. Changing Secure Boot settings can trigger BitLocker recovery on some PCs, so save your BitLocker recovery key before changing firmware settings.

## Build the Windows setup EXE

1. Open the repository's Actions tab.
2. Select Build Drawing Tablet Windows Installer.
3. Choose Run workflow.
4. Download the DrawingTablet-Setup artifact after the workflow succeeds.

The build uses GitHub's Windows runner with the Windows Driver Kit. It builds the IddCx driver, the native software-device helper, the Python receiver EXE, signs the driver catalog with a temporary development certificate, and compiles the Inno Setup installer.

## Install and connect

1. Run DrawingTablet-Setup.exe as Administrator.
2. If you only want to install the app files, leave the test-driver option unchecked.
3. To enable the virtual monitor for development testing, select the test-signing option. This requires Secure Boot to be off and a Windows restart. After restart, the driver install finishes automatically at sign-in.
4. Start the receiver from the Drawing Tablet shortcut.
5. For USB, connect the tablet, enable USB debugging, authorize the PC, and run Setup USB from the Start Menu. In the Android app choose USB (ADB).
6. For Wi-Fi, put both devices on the same private network, start the receiver, enter the PC's IPv4 address in the app, and choose Wi-Fi.

Ports:
- TCP 8765 — tablet touch/pen input.
- TCP 8766 — Windows virtual display stream.

The installer adds inbound Windows Firewall rules for these ports on Private networks only.

## Android app build

The Android app source is in android/app. It targets API 27 and supports Android 6.0+ (minimum API 23). To build the APK, open Actions, select Android Debug APK, run the workflow, and download the drawing-tablet-debug-apk artifact. APK builds should be performed through GitHub Actions, not on the tablet.

## Current development status

This is a working-source integration, not yet a verified release. The driver and installer must still pass a real Windows build/install test on the target PC. Monitor enumeration, pen injection, USB ADB authorization, Wi-Fi firewall behavior, and uninstall cleanup all need hardware validation. The virtual monitor uses desktop capture through MSS for transport; direct GPU-surface encoding inside the driver remains a performance optimization.

## Project layout

- android/app — Android companion application.
- windows/receiver.py — touch receiver and display streamer.
- windows/display_server.py — virtual monitor capture and JPEG transport.
- windows/input_handler.py — synthetic pen input and mouse fallback.
- windows/driver — IddCx driver and software-device helper.
- windows/installer — Inno Setup installer and setup scripts.
- .github/workflows/windows-installer.yml — Windows driver + installer build.
