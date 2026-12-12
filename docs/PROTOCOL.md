# Touch protocol

Transport: TCP, UTF-8, newline-delimited JSON. Default port: **8765**.

Each line is one event. Coordinates are normalized relative to the Android
drawing surface:

- x: 0.0 is left; 1.0 is right.
- y: 0.0 is top; 1.0 is bottom.
- pressure: Android-reported pressure, nominally 0.0–1.0.
- pointer: Android pointer ID.

Example:

    {"type":"touch","action":"down","x":0.25,"y":0.4,"pressure":0.8,"pointer":0}

Actions:
- down: pointer begins contact.
- move: pointer moves while in contact.
- up: pointer ends contact.
- cancel: Android cancels the gesture.

USB mode uses ADB reverse forwarding. Wi-Fi mode connects directly to the
Windows PC's LAN IPv4 address.
