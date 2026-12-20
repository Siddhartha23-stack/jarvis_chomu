"""Local end-to-end smoke test. Starts and stops only its own processes."""
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import Request, urlopen
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8000"

def main():
    children = []
    with tempfile.TemporaryDirectory(dir=ROOT) as directory:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("JARVIS_", "OPENAI_", "ELEVENLABS_"))}
        env.update(JARVIS_DEV_TOKEN=secrets.token_urlsafe(32), JARVIS_DEVICE_ID=str(uuid4()),
                   JARVIS_JOBS_DB=str(Path(directory) / "jobs.sqlite"))
        def post(path, payload):
            req = Request(BASE + path, json.dumps(payload).encode(),
                {"Content-Type": "application/json", "Authorization": "Bearer " + env["JARVIS_DEV_TOKEN"]})
            with urlopen(req, timeout=5) as response:
                return json.load(response)
        def start(module):
            child = subprocess.Popen([sys.executable, "-m", module], cwd=ROOT, env=env,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            children.append(child)
            return child
        try:
            # Refuse to use an existing listener.
            import socket
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 8000))
            backend = start("services.backend.api")
            for _ in range(50):
                if backend.poll() is not None:
                    raise RuntimeError("Backend exited during startup")
                try:
                    with urlopen(BASE + "/health", timeout=1) as response:
                        assert json.load(response)["status"] == "ok"
                    break
                except URLError:
                    time.sleep(0.2)
            else:
                raise RuntimeError("Backend did not become healthy")
            agent = start("agent.windows.runtime.client")
            job = post("/jobs/create", {"tool": "system.info", "arguments": {}})["job"]
            for _ in range(60):
                if agent.poll() is not None:
                    raise RuntimeError("Agent exited unexpectedly")
                result = post("/jobs/status", {"id": job["id"]})["job"]
                if result["state"] == "completed":
                    assert all(result["evidence"].get(k) for k in ("system", "release", "machine"))
                    print("PASS backend health, agent connection, task completion and evidence")
                    break
                time.sleep(0.25)
            else:
                raise RuntimeError("Agent did not complete task")
            import tkinter as tk
            root = tk.Tk()
            try:
                root.withdraw()
                image = tk.PhotoImage(file=str(ROOT / "apps/desktop/assets/sn-monogram.png"))
                assert image.width() > 0 and image.height() > 0
                print("PASS desktop Tkinter and SN image loading")
            finally:
                root.destroy()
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
