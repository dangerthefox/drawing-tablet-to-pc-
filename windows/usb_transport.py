"""Configure ADB reverse forwarding for touch and screen streaming."""
import subprocess
import sys


def main():
    try:
        subprocess.run(["adb", "reverse", "tcp:8765", "tcp:8765"], check=True)
        subprocess.run(["adb", "reverse", "tcp:8766", "tcp:8766"], check=True)
    except FileNotFoundError:
        print("adb not found. Install Android platform-tools and add adb to PATH.")
        sys.exit(1)
    except subprocess.CalledProcessError as error:
        print(f"ADB reverse failed: {error}")
        sys.exit(error.returncode)
    print("USB forwarding ready:")
    print("  touch: tablet localhost:8765 -> PC localhost:8765")
    print("  screen: tablet localhost:8766 -> PC localhost:8766")


if __name__ == "__main__":
    main()
