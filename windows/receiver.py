"""TCP receiver for touch events sent by the Android tablet app."""
import argparse
import json
import socketserver
from input_handler import InputHandler

class TouchRequestHandler(socketserver.StreamRequestHandler):
    def handle(self):
        peer = self.client_address
        print(f"[+] Tablet connected: {peer[0]}:{peer[1]}")
        input_handler = InputHandler()
        try:
            for line in self.rfile:
                try:
                    event = json.loads(line.decode("utf-8"))
                    if event.get("type") == "touch":
                        input_handler.handle(event)
                except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as error:
                    print(f"[!] Ignored invalid event: {error}")
        finally:
            input_handler.release()
            print(f"[-] Tablet disconnected: {peer[0]}:{peer[1]}")

class ThreadedTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

def main():
    parser = argparse.ArgumentParser(description="Android drawing tablet receiver")
    parser.add_argument("--host", default="0.0.0.0", help="Address to listen on")
    parser.add_argument("--port", type=int, default=8765, help="TCP port")
    args = parser.parse_args()
    with ThreadedTCPServer((args.host, args.port), TouchRequestHandler) as server:
        print(f"Drawing Tablet receiver listening on {args.host}:{args.port}")
        print("Allow Python through Windows Firewall if prompted.")
        print("Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping receiver...")

if __name__ == "__main__":
    main()
