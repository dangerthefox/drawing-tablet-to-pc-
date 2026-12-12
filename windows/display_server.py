"""Low-latency JPEG screen streamer for the Android companion app.

This captures an existing Windows monitor. A real extended display is supplied
by the future Indirect Display Driver; this module is the transport/capture layer.
"""
import argparse
import socket
import struct
import threading
import time

import mss
from PIL import Image
from io import BytesIO


class DisplayStreamServer:
    def __init__(self, host="0.0.0.0", port=8766, fps=30, quality=70, monitor=1):
        self.host = host
        self.port = port
        self.frame_interval = 1.0 / max(1, min(int(fps), 60))
        self.quality = max(30, min(int(quality), 95))
        self.monitor = max(1, int(monitor))
        self._stop = threading.Event()
        self._server = None

    def serve_forever(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            self._server = server
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((self.host, self.port))
            server.listen(1)
            server.settimeout(1.0)
            print(f"[DISPLAY] Screen stream listening on {self.host}:{self.port}")
            while not self._stop.is_set():
                try:
                    client, address = server.accept()
                except socket.timeout:
                    continue
                except OSError:
                    break
                print(f"[DISPLAY] Tablet display connected: {address[0]}")
                with client:
                    client.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    try:
                        self._stream_client(client)
                    except (ConnectionError, OSError, BrokenPipeError):
                        pass
                print("[DISPLAY] Tablet display disconnected")

    def _stream_client(self, client):
        with mss.mss() as capture:
            monitors = capture.monitors
            index = min(self.monitor, len(monitors) - 1)
            if index < 1:
                index = 1
            monitor = monitors[index]
            while not self._stop.is_set():
                started = time.perf_counter()
                shot = capture.grab(monitor)
                frame = Image.frombytes("RGB", shot.size, shot.rgb)
                buffer = BytesIO()
                frame.save(buffer, format="JPEG", quality=self.quality, optimize=False)
                payload = buffer.getvalue()
                client.sendall(struct.pack("!I", len(payload)) + payload)
                delay = self.frame_interval - (time.perf_counter() - started)
                if delay > 0:
                    self._stop.wait(delay)

    def shutdown(self):
        self._stop.set()
        if self._server:
            try:
                self._server.close()
            except OSError:
                pass


def main():
    parser = argparse.ArgumentParser(description="Stream a Windows monitor to the tablet")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--quality", type=int, default=70)
    parser.add_argument("--monitor", type=int, default=1, help="mss monitor index (1 is primary)")
    args = parser.parse_args()
    server = DisplayStreamServer(args.host, args.port, args.fps, args.quality, args.monitor)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
