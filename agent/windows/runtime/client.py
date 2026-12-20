"""Outbound agent with bounded reconnect delays and no blind action retries."""
import json
import os
import time
from urllib.error import URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import urlsplit
from uuid import UUID
from agent.windows.runtime import make_heartbeat
from agent.windows.runtime.dispatch import dispatch

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

opener = build_opener(NoRedirect())

def post(path, payload, token):
    base = os.environ.get("JARVIS_BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
    parsed = urlsplit(base)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
        or parsed.query or parsed.fragment) and base != "http://127.0.0.1:8000":
        raise ValueError("Remote backend requires HTTPS")
    req = Request(base + path, json.dumps(payload).encode(),
                  {"Content-Type": "application/json", "Authorization": "Bearer " + token})
    with opener.open(req, timeout=30) as response:
        return json.load(response)

def main():
    token = os.environ.get("JARVIS_DEVICE_TOKEN") or os.environ.get("JARVIS_DEV_TOKEN", "")
    if not token:
        raise SystemExit("Set JARVIS_DEVICE_TOKEN or JARVIS_DEV_TOKEN first")
    try:
        device = UUID(os.environ["JARVIS_DEVICE_ID"])
    except (KeyError, ValueError):
        raise SystemExit("Set JARVIS_DEVICE_ID to a UUID")
    delay = 2
    try:
        while True:
            try:
                heartbeat = make_heartbeat(device).to_dict()
                job = post("/jobs/claim", heartbeat, token)["job"]
                delay = 2
                if job:
                    try:
                        evidence = dispatch(job["tool"], job["arguments"])
                    except Exception:
                        post("/jobs/fail", {"id": job["id"],
                            "heartbeat": make_heartbeat(device).to_dict()}, token)
                    else:
                        post("/jobs/complete", {"heartbeat": make_heartbeat(device).to_dict(),
                             "id": job["id"], "evidence": evidence}, token)
                time.sleep(delay)
            except (URLError, TimeoutError, OSError):
                time.sleep(delay)
                delay = min(delay * 2, 30)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
