"""Versioned, strictly validated read-only tool requests."""
from urllib.parse import urlsplit

SCHEMAS = {
    "system.info": (), "window.inspect": (), "file.metadata": ("path",),
    "document.inspect": ("path",), "git.status": (), "browser.research": ("url",),
    "office.inspect": ("name",), "media.inspect": ("path",), "apps.discover": (),
}

def validate(tool, args):
    if not isinstance(tool, str) or tool not in SCHEMAS or not isinstance(args, dict):
        raise ValueError("Unknown capability")
    if set(args) != set(SCHEMAS[tool]):
        raise ValueError("Invalid arguments")
    for value in args.values():
        if not isinstance(value, str) or not value or len(value) > 2048 or "\0" in value:
            raise ValueError("Invalid argument")
    if "path" in args:
        from pathlib import PureWindowsPath, PurePosixPath
        for path in (PureWindowsPath(args["path"]), PurePosixPath(args["path"])):
            if path.is_absolute() or path.root or path.drive or ".." in path.parts:
                raise ValueError("Relative scoped path required")
    if "name" in args and args["name"] not in ("word", "excel", "powerpoint"):
        raise ValueError("Unsupported Office application")
    if "url" in args:
        url = urlsplit(args["url"])
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("HTTPS URL required")
    return {"tool": tool, "arguments": dict(args), "version": 1}
