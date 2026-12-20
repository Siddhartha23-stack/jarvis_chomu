"""Inspect already-running Office applications through their native COM API."""
import os

PROG_IDS = {"word": "Word.Application", "excel": "Excel.Application", "powerpoint": "PowerPoint.Application"}

def active_office(name):
    if os.name != "nt" or name not in PROG_IDS:
        raise PermissionError("Unsupported Office application")
    import win32com.client
    app = win32com.client.GetActiveObject(PROG_IDS[name])
    return {"application": name, "version": str(app.Version)}
