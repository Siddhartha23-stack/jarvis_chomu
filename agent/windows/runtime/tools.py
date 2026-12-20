"""Local read-only capability registry."""
import platform
from packages.contracts.tasks import authorize

def execute(tool, *, stopped=False):
    if not authorize(tool, stopped=stopped):
        raise PermissionError("Tool denied")
    return {"system": platform.system(), "release": platform.release(),
            "machine": platform.machine()}
