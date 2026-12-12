"""Windows synthetic pen input mapped to the virtual tablet display.

Uses CreateSyntheticPointerDevice(PT_PEN) when available, with mouse fallback.
Pressure is Android-reported touch pressure; the SM-T580 does not provide an
active S Pen digitizer, so this cannot manufacture genuine stylus pressure.
"""
import ctypes
import math
from ctypes import wintypes

import mss
import pyautogui

PT_PEN = 3
POINTER_FEEDBACK_NONE = 2
POINTER_FLAG_NEW = 0x00000001
POINTER_FLAG_INRANGE = 0x00000002
POINTER_FLAG_INCONTACT = 0x00000004
POINTER_FLAG_UPDATE = 0x00002000
POINTER_FLAG_DOWN = 0x00010000
POINTER_FLAG_UP = 0x00040000
POINTER_FLAG_CANCELED = 0x00080000
PEN_MASK_PRESSURE = 0x00000001
PEN_MASK_TILT_X = 0x00000002
PEN_MASK_TILT_Y = 0x00000004

user32 = ctypes.windll.user32


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class POINTER_INFO(ctypes.Structure):
    _fields_ = [
        ("pointerType", ctypes.c_int),
        ("pointerId", wintypes.UINT),
        ("frameId", wintypes.UINT),
        ("pointerFlags", wintypes.DWORD),
        ("sourceDevice", wintypes.HANDLE),
        ("hwndTarget", wintypes.HWND),
        ("ptPixelLocation", POINT),
        ("ptHimetricLocation", POINT),
        ("ptPixelLocationRaw", POINT),
        ("ptHimetricLocationRaw", POINT),
        ("dwTime", wintypes.DWORD),
        ("historyCount", wintypes.UINT),
        ("InputData", ctypes.c_int),
        ("dwKeyStates", wintypes.DWORD),
        ("PerformanceCount", ctypes.c_ulonglong),
        ("ButtonChangeType", ctypes.c_int),
    ]


class POINTER_PEN_INFO(ctypes.Structure):
    _fields_ = [
        ("pointerInfo", POINTER_INFO),
        ("penFlags", wintypes.DWORD),
        ("penMask", wintypes.DWORD),
        ("pressure", wintypes.UINT),
        ("rotation", wintypes.UINT),
        ("tiltX", ctypes.c_int),
        ("tiltY", ctypes.c_int),
    ]


class POINTER_TYPE_INFO(ctypes.Union):
    _fields_ = [("type", ctypes.c_int), ("penInfo", POINTER_PEN_INFO)]


class InputHandler:
    def __init__(self, monitor_index=2):
        self.monitor_index = max(1, int(monitor_index))
        self.is_down = False
        self.last_x = None
        self.last_y = None
        self.pen_device = None
        self.pen_available = False
        self.virtual_left = user32.GetSystemMetrics(76)  # SM_XVIRTUALSCREEN
        self.virtual_top = user32.GetSystemMetrics(77)   # SM_YVIRTUALSCREEN

        with mss.mss() as capture:
            monitors = capture.monitors
            index = min(self.monitor_index, len(monitors) - 1)
            self.monitor = monitors[index]
            if index < 1:
                self.monitor = monitors[1]

        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0
        pyautogui.MINIMUM_DURATION = 0
        pyautogui.MINIMUM_SLEEP = 0

        try:
            user32.CreateSyntheticPointerDevice.argtypes = [
                ctypes.c_int, wintypes.ULONG, ctypes.c_int
            ]
            user32.CreateSyntheticPointerDevice.restype = wintypes.HANDLE
            self.pen_device = user32.CreateSyntheticPointerDevice(
                PT_PEN, 1, POINTER_FEEDBACK_NONE
            )
            self.pen_available = bool(self.pen_device)
        except (AttributeError, OSError):
            self.pen_available = False

        if not self.pen_available:
            print("[INPUT] Synthetic pen injection unavailable; using mouse fallback.")
        else:
            print(f"[INPUT] Synthetic pen input mapped to monitor {self.monitor_index}.")

    def _map_position(self, event):
        x = max(0.0, min(1.0, float(event.get("x", 0.0))))
        y = max(0.0, min(1.0, float(event.get("y", 0.0))))
        return (
            round(self.monitor["left"] + x * (self.monitor["width"] - 1)),
            round(self.monitor["top"] + y * (self.monitor["height"] - 1)),
        )

    def _filter(self, x, y, action):
        if action in ("down", "up", "cancel") or self.last_x is None:
            self.last_x, self.last_y = x, y
            return x, y
        dx, dy = x - self.last_x, y - self.last_y
        distance = math.hypot(dx, dy)
        if distance < 0.8:
            return self.last_x, self.last_y
        alpha = 0.65 if distance < 4 else (0.88 if distance < 16 else 1.0)
        x = round(self.last_x + alpha * dx)
        y = round(self.last_y + alpha * dy)
        self.last_x, self.last_y = x, y
        return x, y

    def _inject_pen(self, x, y, action, pressure):
        info = POINTER_TYPE_INFO()
        pen = info.penInfo
        pi = pen.pointerInfo
        pi.pointerType = PT_PEN
        pi.pointerId = 1
        pi.ptPixelLocation = POINT(x - self.virtual_left, y - self.virtual_top)
        pi.ptPixelLocationRaw = pi.ptPixelLocation
        pen.penMask = PEN_MASK_PRESSURE
        pen.pressure = max(0, min(1024, round(float(pressure) * 1024)))

        if action == "down":
            pi.pointerFlags = POINTER_FLAG_NEW | POINTER_FLAG_INRANGE | POINTER_FLAG_INCONTACT | POINTER_FLAG_DOWN
        elif action == "move":
            pi.pointerFlags = POINTER_FLAG_INRANGE | POINTER_FLAG_INCONTACT | POINTER_FLAG_UPDATE
        elif action == "up":
            pi.pointerFlags = POINTER_FLAG_INRANGE | POINTER_FLAG_UP
        else:
            pi.pointerFlags = POINTER_FLAG_CANCELED | POINTER_FLAG_UP

        user32.InjectSyntheticPointerInput.argtypes = [
            wintypes.HANDLE, ctypes.POINTER(POINTER_TYPE_INFO), wintypes.UINT
        ]
        user32.InjectSyntheticPointerInput.restype = wintypes.BOOL
        if not user32.InjectSyntheticPointerInput(self.pen_device, ctypes.byref(info), 1):
            raise ctypes.WinError(ctypes.get_last_error())

    def handle(self, event):
        x, y = self._map_position(event)
        action = event.get("action")
        x, y = self._filter(x, y, action)
        pressure = max(0.0, min(1.0, float(event.get("pressure", 1.0))))

        if self.pen_available:
            try:
                if action in ("down", "move", "up", "cancel"):
                    self._inject_pen(x, y, action, pressure)
                    self.is_down = action not in ("up", "cancel")
                    if action in ("up", "cancel"):
                        self.last_x = self.last_y = None
                    return
            except Exception as error:
                print(f"[INPUT] Pen injection failed ({error}); switching to mouse.")
                self.pen_available = False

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
            if self.pen_available:
                try:
                    self._inject_pen(self.last_x or 0, self.last_y or 0, "cancel", 0.0)
                except Exception:
                    pass
            else:
                pyautogui.mouseUp(_pause=False)
            self.is_down = False

    def close(self):
        self.release()
        if self.pen_device:
            try:
                user32.DestroySyntheticPointerDevice(self.pen_device)
            except Exception:
                pass
            self.pen_device = None
