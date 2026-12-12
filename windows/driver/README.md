# Drawing Tablet virtual display driver

This folder contains the first native Windows Indirect Display Driver (IDD) implementation for the Drawing Tablet project.

## Implementation base

The UMDF/IddCx lifecycle, monitor enumeration, mode reporting, Direct3D device setup, and swap-chain processing structure are adapted from Microsoft's official **Windows Driver Samples / Indirect Display Driver Sample**:

https://github.com/microsoft/Windows-driver-samples/tree/main/video/IndirectDisplay

Microsoft's sample is deliberately minimal. Its swap-chain loop currently releases frames without encoding or forwarding them. This initial integration therefore establishes the virtual monitor driver foundation; it does **not yet transport desktop frames to the Android tablet**. The next driver milestone is to hand acquired D3D surfaces to a low-latency encoder/transport path and connect that to the existing Android display client.

## Build requirements

- Windows 11 SDK and a matching Windows Driver Kit (WDK)
- Visual Studio 2022 with Desktop development with C++ and the WDK integration
- x64 build for the current Windows PC target

Build from a Developer Command Prompt:

```powershell
msbuild windows\driver\DrawingTabletDriver.vcxproj /p:Configuration=Release /p:Platform=x64
```

The generated driver package must be catalog-signed before Windows will install it. A production release requires an appropriate Microsoft driver-signing route. Do not disable Windows driver-signature enforcement for a release build.

## Installation status

The INF declares the virtual display device hardware ID `Root\DrawingTabletDriver`. A companion installer still needs to create that software device instance, stage the signed driver package, and install the user-mode receiver. This repository does not yet contain a finished or signed setup EXE.

## License and attribution

The driver implementation is derived from Microsoft's Windows Driver Samples and retains Microsoft's copyright notice in the source. Review the upstream repository license before redistributing binaries.
