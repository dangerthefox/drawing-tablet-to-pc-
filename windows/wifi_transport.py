"""Print local IPv4 addresses the Android tablet can connect to."""
import socket

def main():
    hostname = socket.gethostname()
    print(f"Computer: {hostname}")
    found = set()
    try:
        for result in socket.getaddrinfo(hostname, None, socket.AF_INET):
            address = result[4][0]
            if not address.startswith("127.") and address not in found:
                found.add(address)
                print(f"Enter this address in the Android app: {address}")
    except socket.gaierror as error:
        print(f"Could not determine local addresses: {error}")

if __name__ == "__main__":
    main()
