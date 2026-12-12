# Drawing Tablet virtual display driver

This folder contains the Windows Indirect Display Driver (IddCx) foundation and a native software-device creator.

## Implemented in this milestone

- IddCx UMDF driver lifecycle and virtual-monitor mode enumeration, based on Microsoft's official IddSampleDriver.
- A SwDeviceCreate helper that creates the software device instance expected by the INF.
- An elevated PowerShell staging script that installs the driver package with PnPUtil and launches the device helper.

The helper intentionally remains running while the virtual monitor is present. Press Enter in its console window to remove the software device. The install script then starts the existing receiver with --monitor 2, so the Android display client receives the virtual monitor through the same length-prefixed JPEG stream used by the current app. If Windows assigns a different MSS monitor index, adjust that argument.

## Build requirements

- Windows 11 SDK
- Visual Studio 2022 with Desktop development with C++
- Windows Driver Kit (WDK) with Visual Studio integration

Build the device helper:

    msbuild windows\driver\device_creator\DeviceCreator.sln /p:Configuration=Release /p:Platform=x64

Build the IddCx driver:

    msbuild windows\driver\DrawingTabletDriver.sln /p:Configuration=Release /p:Platform=x64

Copy the generated DrawingTabletDriver.dll, the INF, and the generated catalog into one driver package directory before running install-driver.ps1.

## Not finished yet

This is not yet a finished SuperDisplay-equivalent driver or signed installer. The IddCx sample's swap-chain callback still does not forward its swap-chain buffers directly. This milestone uses Windows desktop capture (MSS) against the virtual monitor after Windows enumerates it, then sends JPEG frames to the Android client. A direct GPU-surface-to-encoder path remains future optimization. Driver package signing and installation have not yet been tested on the target PC.

Windows requires a properly catalog-signed driver package. A production release needs an appropriate Microsoft signing process. Do not turn off Windows driver-signature enforcement to install an unsigned release.

## Upstream reference

The IddCx lifecycle and swap-chain structure are derived from Microsoft's Windows Driver Samples:
https://github.com/microsoft/Windows-driver-samples/tree/main/video/IndirectDisplay

The software-device creator follows Microsoft's IddSampleApp pattern and Software Device API:
https://learn.microsoft.com/windows/win32/api/swdevice/nf-swdevice-swdevicecreate
