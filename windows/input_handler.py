"""Starter backend mapping tablet touches to Windows mouse events.
This is not a native pen/tablet driver. Pressure is received by the protocol
but cannot be exposed as real pen pressure through this mouse backend.
"""
import pyautogui

class InputHandler:
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
        self.is_down = False
        pyautogui.FAILSAFE = False

    def handle(self, event):
        x = max(0.0, min(1.0, float(event.get("x", 0.0))))
        y = max(0.0, min(1.0, float(event.get("y", 0.0))))
        screen_x = round(x * (self.screen_width - 1))
        screen_y = round(y * (self.screen_height - 1))
        action = event.get("action")
        if action == "down":
            pyautogui.moveTo(screen_x, screen_y)
            pyautogui.mouseDown()
            self.is_down = True
        elif action == "move":
            pyautogui.moveTo(screen_x, screen_y)
        elif action in ("up", "cancel"):
            pyautogui.moveTo(screen_x, screen_y)
            self.release()

    def release(self):
        if self.is_down:
            pyautogui.mouseUp()
            self.is_down = False
