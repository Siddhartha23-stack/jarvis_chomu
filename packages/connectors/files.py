"""Scoped file metadata inspection."""
from pathlib import Path

def file_metadata(root, relative):
    base = Path(root).resolve(strict=True)
    target = (base / relative).resolve(strict=True)
    if not target.is_relative_to(base):
        raise PermissionError("Path outside permitted root")
    stat = target.stat()
    return {"name": target.name, "size": stat.st_size, "is_file": target.is_file()}
