"""Local capability dispatch. File and browser access require local opt-in."""
import os
from pathlib import Path
from packages.contracts.capabilities import validate
from agent.windows.runtime.tools import execute

def dispatch(tool, arguments):
    validate(tool, arguments)
    if tool == "system.info":
        return execute(tool)
    if tool == "window.inspect":
        if os.environ.get("JARVIS_ALLOW_WINDOW") != "1":
            raise PermissionError("Window observation disabled")
        from agent.windows.runtime.observation import foreground_window
        return foreground_window()
    if tool == "browser.research":
        if os.environ.get("JARVIS_ALLOW_BROWSER") != "1":
            raise PermissionError("Browser research disabled")
        from packages.connectors.browser import research
        return research(arguments["url"])
    if tool == "apps.discover":
        from packages.connectors.applications import discover
        return {"installed": {name: bool(path) for name, path in discover().items()}}
    if tool == "office.inspect":
        if os.environ.get("JARVIS_ALLOW_OFFICE") != "1":
            raise PermissionError("Office access disabled")
        from packages.connectors.office import active_office
        return active_office(arguments["name"])
    root = os.environ.get("JARVIS_WORKSPACE")
    if not root or not Path(root).is_dir():
        raise PermissionError("Local workspace not configured")
    if tool == "file.metadata":
        from packages.connectors.files import file_metadata
        return file_metadata(root, arguments["path"])
    if tool == "document.inspect":
        from packages.connectors.documents import inspect_document
        return inspect_document(root, arguments["path"])
    if tool == "media.inspect":
        from packages.connectors.media import inspect_media
        return inspect_media(root, arguments["path"])
    if tool == "git.status":
        from packages.connectors.development import git_status
        return {"status": git_status(root)}
    raise PermissionError("Capability denied")
