# Drawing Tablet to PC

Turn an Android tablet into a PC display and touch-input surface.

## Target device
- Samsung Galaxy Tab A 10.1 (2016), SM-T580
- Android 8.1.0 / API 27
- 1200 × 1920 display

## Current features
- Android touch streaming to Windows over USB (ADB reverse) or Wi-Fi.
- Windows mouse-input backend for drawing apps.
- PC monitor streaming to the tablet over USB or Wi-Fi.
- Android app modes: **DRAW** and **PC SCREEN**.

## Important current-stage limitation
The PC SCREEN mode currently mirrors an existing Windows monitor using JPEG frames. It does not yet create a new extended Windows display. The next major milestone is a Windows Indirect Display Driver (IddCx) so Windows can treat the tablet as a separate monitor and allow windows to be dragged onto it.

The SM-T580 does not have an active S Pen digitizer. Finger or capacitive stylus input cannot provide genuine pen pressure or hover. The app forwards Android-reported touch pressure, but it is not equivalent to real active-pen pressure.

## Windows setup
1. Install Python 3.10 or newer.
2. In `windows/`, run `py -m pip install -r requirements.txt`.
3. Start both services with `py receiver.py`.

Ports:
- TCP **8765** — touch input from tablet to PC.
- TCP **8766** — PC screen stream to tablet.

Allow the receiver through Windows Firewall when prompted.

## USB setup
With USB debugging enabled and the tablet connected, run this from the project root:

`py windows/usb_transport.py`

This forwards both ports through ADB:
- tablet localhost:8765 → PC localhost:8765
- tablet localhost:8766 → PC localhost:8766

Choose **USB (ADB)** in the Android app.

## Wi-Fi setup
Put the tablet and PC on the same network. Find the PC IPv4 address with `ipconfig`, enter it in the Android app, and choose **Wi-Fi**.

## Android build
The Android app uses Kotlin and Gradle. It targets API 27 and supports Android 6.0+ (minimum API 23). Build the APK using the repository's Android build workflow when available, or a compatible Android Gradle environment.

## Windows EXE
The **Build Windows Receiver EXE** workflow creates the standalone receiver. Open the repository's Actions tab, select that workflow, choose **Run workflow**, and download the **DrawingTablet-Windows** artifact after it completes. The EXE starts both the touch receiver and screen streamer.

## Roadmap
- [x] Android touch streaming foundation
- [x] USB ADB and Wi-Fi transport foundation
- [x] Windows TCP receiver and mouse-input prototype
- [x] PC screen mirroring to Android
- [ ] Actual extended monitor using a Windows IddCx virtual display driver
- [ ] Hardware-accelerated H.264/HEVC streaming
- [ ] Drawing-area calibration and multi-monitor mapping
- [ ] Native virtual pen/tablet driver (pressure depends on input hardware)
- [ ] Latency diagnostics and adaptive quality
