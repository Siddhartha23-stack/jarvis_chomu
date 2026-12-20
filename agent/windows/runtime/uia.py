"""Optional Windows UI Automation inspection using pywinauto."""
import os

def inspect_active():
    if os.name != "nt":
        raise OSError("Windows required")
    from pywinauto import Desktop
    window = Desktop(backend="uia").get_active()
    return {"title": window.window_text(),
            "controls": [{"name": c.window_text()[:200], "type": c.element_info.control_type}
                         for c in window.descendants()[:200]]}
