"""Start the local JARVIS stack with temporary development credentials."""
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]

def main():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 8000))
    env = os.environ.copy()
    env.update(JARVIS_DEV_TOKEN=secrets.token_urlsafe(32), JARVIS_DEVICE_ID=str(uuid4()),
               JARVIS_SPEAK="1")
    for key in ("JARVIS_USER_DB", "JARVIS_IDENTITY_DB", "JARVIS_USER_TOKEN", "JARVIS_DEVICE_TOKEN", "JARVIS_BACKEND_URL"):
        env.pop(key, None)
    children = []
    def start(module, hidden=True):
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" and hidden else 0
        process = subprocess.Popen([sys.executable, "-m", module], cwd=ROOT, env=env,
                                   creationflags=flags)
        children.append(process)
        return process
    try:
        backend = start("services.backend.api")
        for _ in range(50):
            if backend.poll() is not None:
                raise RuntimeError("Backend failed to start")
            try:
                with urlopen("http://127.0.0.1:8000/health", timeout=1):
                    break
            except URLError:
                time.sleep(0.2)
        else:
            raise RuntimeError("Backend did not become healthy")
        start("agent.windows.runtime.client")
        desktop = start("apps.desktop", hidden=False)
        desktop.wait()
    finally:
        for child in reversed(children):
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()

if __name__ == "__main__":
    main()
