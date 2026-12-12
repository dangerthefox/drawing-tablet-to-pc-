# Network protocols

## Touch input
Transport: TCP, UTF-8, newline-delimited JSON. Default port: **8765**.

Each line is one event. Coordinates are normalized relative to the Android touch
surface:
- x: 0.0 is left; 1.0 is right.
- y: 0.0 is top; 1.0 is bottom.
- pressure: Android-reported pressure, nominally 0.0–1.0.
- pointer: Android pointer ID.

Example:

    {"type":"touch","action":"down","x":0.25,"y":0.4,"pressure":0.8,"pointer":0}

Actions are `down`, `move`, `up`, and `cancel`.

## PC screen stream
Transport: TCP. Default port: **8766**.

Each frame is sent as:
1. 4-byte unsigned big-endian JPEG payload length.
2. Exactly that many JPEG bytes.

The stream currently captures an existing Windows monitor using MSS and Pillow.
The default monitor index is 1 (the primary display). Frame rate defaults to 30
FPS and JPEG quality defaults to 70. The stream is intentionally simple for the
first end-to-end prototype; a later transport will use hardware-accelerated
video encoding once the extended-display path is in place.

## USB and Wi-Fi
USB mode uses ADB reverse forwarding for both TCP ports:
- 8765 for touch events.
- 8766 for screen frames.

Wi-Fi mode connects directly to the Windows PC's LAN IPv4 address on both ports.
