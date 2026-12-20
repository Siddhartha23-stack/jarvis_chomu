"""Explicitly approved Windows operations."""
import os
from pathlib import Path
import subprocess
from packages.security.approval import verify
from packages.connectors.applications import discover

def launch_app(name, approval, secret, used):
    if os.name != "nt":
        raise OSError("Windows required")
    executable = discover().get(name)
    if not executable or Path(executable).suffix.lower() != ".exe":
        raise PermissionError("Executable unavailable")
    target = str(Path(executable).resolve(strict=True))
    action = {"tool": "app.launch", "name": name, "target": target}
    if not verify(approval, action, secret, used):
        raise PermissionError("Approval invalid")
    used.add(approval.nonce)
    return subprocess.Popen([target], shell=False).pid

def invoke_control(handle, title, control_id, approval, secret, used):
    if os.name != "nt":
        raise OSError("Windows required")
    from pywinauto import Desktop
    action = {"tool": "uia.invoke", "handle": handle, "title": title, "control_id": control_id}
    if not verify(approval, action, secret, used):
        raise PermissionError("Approval invalid")
    window = Desktop(backend="uia").window(handle=handle)
    if window.window_text() != title or not control_id:
        raise PermissionError("Window identity changed")
    control = window.child_window(auto_id=control_id)
    if not control.exists() or not control.is_enabled():
        raise PermissionError("Control unavailable")
    used.add(approval.nonce)
    control.invoke()
    return {"invoked": control_id, "verification": "requires application postcondition"}
