"""TCP touch receiver and SuperDisplay monitor streamer."""
import argparse
import socketserver
import threading
from input_handler import InputHandler
from display_server import DisplayStreamServer


class TouchRequestHandler(socketserver.StreamRequestHandler):
    def handle(self):
        peer = self.client_address
        print(f"[+] Tablet connected: {peer[0]}:{peer[1]}")
        input_handler = InputHandler(self.server.input_monitor)
        try:
            for line in self.rfile:
                try:
                    import json
                    event = json.loads(line.decode("utf-8"))
                    if event.get("type") == "touch":
                        input_handler.handle(event)
                except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as error:
                    print(f"[!] Ignored invalid event: {error}")
        finally:
            input_handler.close()
            print(f"[-] Tablet disconnected: {peer[0]}:{peer[1]}")


class ThreadedTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    parser = argparse.ArgumentParser(description="Android drawing tablet receiver")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--display-port", type=int, default=8766)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--quality", type=int, default=70)
    parser.add_argument("--monitor", default="superdisplay", help="'superdisplay', 'primary', or an MSS monitor index")
    parser.add_argument("--input-monitor", default="superdisplay", help="Display receiving pen input")
    args = parser.parse_args()

    display_server = DisplayStreamServer(
        host=args.host, port=args.display_port, fps=args.fps,
        quality=args.quality, monitor=args.monitor
    )
    threading.Thread(target=display_server.serve_forever, name="DisplayStreamer", daemon=True).start()

    with ThreadedTCPServer((args.host, args.port), TouchRequestHandler) as server:
        server.input_monitor = args.input_monitor
        print(f"Drawing Tablet touch receiver listening on {args.host}:{args.port}")
        print(f"SuperDisplay stream target: {args.monitor}; pen target: {args.input_monitor}")
        print(f"PC screen stream listening on {args.host}:{args.display_port}")
        print("USB requires ADB reverse forwarding for ports 8765 and 8766.")
        print("Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping receiver...")
        finally:
            display_server.shutdown()


if __name__ == "__main__":
    main()
