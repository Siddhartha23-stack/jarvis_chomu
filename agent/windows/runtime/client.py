"""Outbound development agent. Only system.info is executable."""
import json
import os
import time
from urllib.request import Request, urlopen
from uuid import UUID
from agent.windows.runtime import make_heartbeat
from agent.windows.runtime.tools import execute

def post(path, payload, token):
    base = os.environ.get("JARVIS_BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
    from urllib.parse import urlsplit
    parsed = urlsplit(base)
    if parsed.scheme != "https" and base != "http://127.0.0.1:8000":
        raise ValueError("Remote backend requires HTTPS")
    req = Request(base + path, json.dumps(payload).encode(),
                  {"Content-Type": "application/json", "Authorization": "Bearer " + token})
    with urlopen(req, timeout=10) as response:
        return json.load(response)

def main():
    token = os.environ.get("JARVIS_DEVICE_TOKEN") or os.environ.get("JARVIS_DEV_TOKEN", "")
    if not token:
        raise SystemExit("Set JARVIS_DEV_TOKEN first")
    try:
        device = UUID(os.environ["JARVIS_DEVICE_ID"])
    except (KeyError, ValueError):
        raise SystemExit("Set JARVIS_DEVICE_ID to a UUID")
    try:
        while True:
            heartbeat = make_heartbeat(device).to_dict()
            job = post("/jobs/claim", heartbeat, token)["job"]
            if job:
                evidence = execute(job["tool"])
                post("/jobs/complete", {"heartbeat": make_heartbeat(device).to_dict(),
                     "id": job["id"], "evidence": evidence}, token)
            time.sleep(2)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
