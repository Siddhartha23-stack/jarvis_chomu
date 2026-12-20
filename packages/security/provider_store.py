"""Store provider settings with Windows current-user DPAPI."""
import json
import os
from pathlib import Path
import tempfile
from packages.security.vault import protect, unprotect

def location():
    return Path(os.environ.get("JARVIS_VAULT_PATH", ".local/providers.dpapi"))

def load():
    path = location()
    if not path.exists():
        return {}
    return json.loads(unprotect(path.read_bytes()).decode("utf-8"))

def save(values):
    path = location()
    path.parent.mkdir(parents=True, exist_ok=True)
    encrypted = protect(json.dumps(values).encode("utf-8"))
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(encrypted)
    try:
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()
