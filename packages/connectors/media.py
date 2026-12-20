"""Inspect a scoped media file using ffprobe when installed."""
import json
from pathlib import Path
import shutil
import subprocess

def inspect_media(root, relative):
    base = Path(root).resolve(strict=True)
    path = (base / relative).resolve(strict=True)
    if not path.is_relative_to(base) or not path.is_file():
        raise PermissionError("Media outside scope")
    executable = shutil.which("ffprobe")
    if not executable:
        raise FileNotFoundError("ffprobe not installed")
    output = subprocess.run([executable, "-v", "error", "-show_entries",
        "format=duration,format_name", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=15, check=True, shell=False)
    return json.loads(output.stdout)
