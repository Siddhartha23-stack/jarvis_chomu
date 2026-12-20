"""Read-only Windows foreground window observation."""
import ctypes
import os

def foreground_window():
    if os.name != "nt":
        raise OSError("Windows required")
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = ctypes.c_void_p
    user32.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
    user32.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
    handle = user32.GetForegroundWindow()
    if not handle:
        return {"available": False}
    length = min(user32.GetWindowTextLengthW(handle), 4096)
    title = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(handle, title, length + 1)
    return {"available": True, "title": title.value}
