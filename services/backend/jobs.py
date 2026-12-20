"""In-memory development queue for a single read-only agent capability."""
from threading import Lock
from uuid import uuid4

class Jobs:
    def __init__(self):
        self.lock = Lock()
        self.items = {}

    def create(self):
        with self.lock:
            key = str(uuid4())
            self.items[key] = {"id": key, "tool": "system.info", "state": "ready"}
            return dict(self.items[key])

    def claim(self):
        with self.lock:
            for job in self.items.values():
                if job["state"] == "ready":
                    job["state"] = "running"
                    return dict(job)
        return None

    def complete(self, key, result):
        if not isinstance(result, dict) or set(result) != {"system", "release", "machine"}:
            raise ValueError("Invalid evidence")
        if not all(isinstance(value, str) and len(value) <= 256 for value in result.values()):
            raise ValueError("Invalid evidence")
        with self.lock:
            job = self.items.get(key)
            if not job or job["state"] != "running":
                raise ValueError("Invalid job state")
            job.update(state="completed", evidence=result)
            return dict(job)

    def cancel(self, key):
        with self.lock:
            job = self.items.get(key)
            if not job or job["state"] != "ready":
                raise ValueError("Only queued jobs can be cancelled")
            job["state"] = "cancelled"
            return dict(job)

    def status(self, key):
        with self.lock:
            job = self.items.get(key)
            if job is None:
                raise ValueError("Unknown job")
            return dict(job)
