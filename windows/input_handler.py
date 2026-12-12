"""Low-latency Windows mouse mapping with light adaptive jitter filtering."""
import math
import pyautogui


class InputHandler:
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
        self.is_down = False
        self.last_x = None
        self.last_y = None
        pyautogui.FAILSAFE = False

        # PyAutoGUI pauses after every call by default (100 ms). That is
        # disastrous for a live drawing stream, so disable its global delay.
        pyautogui.PAUSE = 0
        pyautogui.MINIMUM_DURATION = 0
        pyautogui.MINIMUM_SLEEP = 0

    def _map_position(self, event):
        x = max(0.0, min(1.0, float(event.get("x", 0.0))))
        y = max(0.0, min(1.0, float(event.get("y", 0.0))))
        return (
            round(x * (self.screen_width - 1)),
            round(y * (self.screen_height - 1)),
        )

    def _filter(self, x, y, action):
        if action in ("down", "up", "cancel") or self.last_x is None:
            self.last_x, self.last_y = x, y
            return x, y

        dx, dy = x - self.last_x, y - self.last_y
        distance = math.hypot(dx, dy)

        # Ignore sub-pixel sensor noise; use progressively less smoothing as
        # movement gets faster so intentional strokes remain responsive.
        if distance < 1.25:
            return self.last_x, self.last_y
        if distance < 5:
            alpha = 0.42
        elif distance < 18:
            alpha = 0.72
        else:
            alpha = 0.94

        filtered_x = round(self.last_x + alpha * dx)
        filtered_y = round(self.last_y + alpha * dy)
        self.last_x, self.last_y = filtered_x, filtered_y
        return filtered_x, filtered_y

    def handle(self, event):
        x, y = self._map_position(event)
        action = event.get("action")
        x, y = self._filter(x, y, action)

        if action == "down":
            pyautogui.moveTo(x, y, _pause=False)
            pyautogui.mouseDown(_pause=False)
            self.is_down = True
        elif action == "move":
            pyautogui.moveTo(x, y, _pause=False)
        elif action in ("up", "cancel"):
            pyautogui.moveTo(x, y, _pause=False)
            self.release()
            self.last_x = self.last_y = None

    def release(self):
        if self.is_down:
            pyautogui.mouseUp(_pause=False)
            self.is_down = False
