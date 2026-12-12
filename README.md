# Drawing Tablet to PC

Turn an Android tablet into a touch drawing surface for a Windows PC.

## Target device
- Samsung Galaxy Tab A 10.1 (2016), SM-T580
- Android 8.1.0 / API 27
- 1200 × 1920 display

## Transports
- USB through ADB reverse TCP forwarding
- Wi-Fi through direct TCP on the local network

## Prototype status
The first prototype streams normalized touch coordinates and Android-reported pressure values to a Windows receiver. The initial Windows backend maps touch to mouse input for testing in Paint or Krita.

**Hardware limitation:** the SM-T580 does not have an active S Pen digitizer. Finger or capacitive stylus input cannot provide genuine pen pressure or hover. Native pressure-sensitive tablet support will require a future Windows virtual tablet driver and compatible input hardware.

## Windows setup
1. Install Python 3.10 or newer.
2. In `windows/`, run `py -m pip install -r requirements.txt`.
3. Start the receiver with `py receiver.py`.

The receiver listens on TCP port 8765. Allow Python through Windows Firewall when prompted.

## USB setup
With USB debugging enabled and the tablet connected, run this from the project root:

`adb reverse tcp:8765 tcp:8765`

Choose USB (ADB) in the Android app and connect.

## Wi-Fi setup
Put the tablet and PC on the same network. Find the PC IPv4 address with `ipconfig`, enter it in the Android app, choose Wi-Fi, and connect.

## Android build
The Android app uses Kotlin and Gradle. It targets API 27 and supports Android 6.0+ (minimum API 23). Open the project in Android Studio or build with a compatible JDK/Gradle environment.

See [docs/PROTOCOL.md](docs/PROTOCOL.md) for the newline-delimited JSON TCP protocol.

## Roadmap
- [x] Android touch streaming foundation
- [x] USB ADB and Wi-Fi transport foundation
- [x] Windows TCP receiver and mouse-input prototype
- [ ] Drawing-area calibration and multi-monitor mapping
- [ ] Reconnection and latency diagnostics
- [ ] Native Windows virtual tablet driver
- [ ] GitHub Actions APK build


## Download the Windows EXE

The standalone Windows receiver is built by the **Build Windows Receiver EXE** workflow.

1. Open the repository's **Actions** tab.
2. Select **Build Windows Receiver EXE**.
3. Choose **Run workflow** and run it on the default branch.
4. When it finishes, open the run and download the **DrawingTablet-Windows** artifact.
5. Extract the ZIP. Run `Start-Receiver.bat` or `DrawingTabletReceiver.exe`.

For USB, connect the tablet with USB debugging enabled and run `Setup-USB.bat` from the extracted package. This helper requires Android platform-tools (`adb`) installed and available on PATH. For Wi-Fi, put both devices on the same network and enter the PC's IPv4 address in the Android app.

The workflow is manual-only; adding or editing source files will not automatically start a Windows build.
