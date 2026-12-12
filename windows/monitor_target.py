"""Locate the SuperDisplay virtual monitor by its Windows display-device name."""
import ctypes
from ctypes import wintypes


class RECT(ctypes.Structure):
    _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                ("right", wintypes.LONG), ("bottom", wintypes.LONG)]


class MONITORINFOEXW(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", RECT),
                ("rcWork", RECT), ("dwFlags", wintypes.DWORD),
                ("szDevice", wintypes.WCHAR * 32)]


class DISPLAY_DEVICEW(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("DeviceName", wintypes.WCHAR * 32),
                ("DeviceString", wintypes.WCHAR * 128),
                ("StateFlags", wintypes.DWORD), ("DeviceID", wintypes.WCHAR * 128),
                ("DeviceKey", wintypes.WCHAR * 128)]


def _superdisplay_rect():
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    found = []

    callback_type = ctypes.WINFUNCTYPE(
        wintypes.BOOL, wintypes.HANDLE, wintypes.HDC,
        ctypes.POINTER(RECT), wintypes.LPARAM
    )

    def visit(hmonitor, _hdc, _rect, _data):
        info = MONITORINFOEXW()
        info.cbSize = ctypes.sizeof(info)
        if not user32.GetMonitorInfoW(hmonitor, ctypes.byref(info)):
            return True
        device = DISPLAY_DEVICEW()
        device.cb = ctypes.sizeof(device)
        if user32.EnumDisplayDevicesW(info.szDevice, 0, ctypes.byref(device), 0):
            label = (device.DeviceString or "") + " " + (device.DeviceName or "")
            if "superdisplay" in label.casefold():
                r = info.rcMonitor
                found.append((r.left, r.top, r.right - r.left, r.bottom - r.top, label.strip()))
        return True

    callback = callback_type(visit)
    if not user32.EnumDisplayMonitors(None, None, callback, 0):
        raise ctypes.WinError(ctypes.get_last_error())
    return found


def resolve_monitor(capture, selector="superdisplay"):
    """Return an MSS monitor dict. selector may be 'superdisplay' or an index."""
    if str(selector).isdigit():
        index = int(selector)
        if 1 <= index < len(capture.monitors):
            return capture.monitors[index]
        raise RuntimeError(f"Monitor index {index} does not exist. MSS found {len(capture.monitors)-1} displays.")

    if str(selector).casefold() in ("primary", "1"):
        return capture.monitors[1]

    candidates = _superdisplay_rect()
    if not candidates:
        raise RuntimeError(
            "SuperDisplay virtual monitor was not found. Install/enable the SuperDisplay Windows driver, "
            "connect/enable its virtual display, then restart Drawing Tablet."
        )
    for left, top, width, height, label in candidates:
        for monitor in capture.monitors[1:]:
            if (monitor["left"], monitor["top"], monitor["width"], monitor["height"]) == (left, top, width, height):
                print(f"[DISPLAY] Using {label}: {width}x{height} at ({left},{top})")
                return monitor
    raise RuntimeError(
        "Windows reports a SuperDisplay monitor, but MSS could not match its screen rectangle. "
        "Try restarting the SuperDisplay display and Drawing Tablet."
    )
