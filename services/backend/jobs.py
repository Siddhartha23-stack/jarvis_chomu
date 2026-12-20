"""Durable read-only job queue. Interrupted jobs become uncertain on restart."""
import json
import sqlite3
from threading import Lock
from uuid import uuid4

class Jobs:
    def __init__(self, path=":memory:"):
        self.lock = Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS audit (seq INTEGER PRIMARY KEY, job_id TEXT, event TEXT, stamp TEXT DEFAULT CURRENT_TIMESTAMP)")
            self.db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, state TEXT NOT NULL, evidence TEXT)")
            self.db.execute("UPDATE jobs SET state='uncertain' WHERE state='running'")

    def _audit(self, key, event):
        self.db.execute("INSERT INTO audit(job_id,event) VALUES (?,?)", (key, event))

    def create(self):
        with self.lock, self.db:
            key = str(uuid4())
            self.db.execute("INSERT INTO jobs VALUES (?, 'ready', NULL)", (key,))
            self._audit(key, "created")
            return {"id": key, "tool": "system.info", "state": "ready"}

    def _read(self, key):
        row = self.db.execute("SELECT state,evidence FROM jobs WHERE id=?", (key,)).fetchone()
        if not row:
            raise ValueError("Unknown job")
        result = {"id": key, "tool": "system.info", "state": row[0]}
        if row[1]:
            result["evidence"] = json.loads(row[1])
        return result

    def claim(self):
        with self.lock, self.db:
            row = self.db.execute("SELECT id FROM jobs WHERE state='ready' ORDER BY rowid LIMIT 1").fetchone()
            if not row:
                return None
            self.db.execute("UPDATE jobs SET state='running' WHERE id=?", row)
            self._audit(row[0], "claimed")
            return self._read(row[0])

    def complete(self, key, result):
        if not isinstance(result, dict) or set(result) != {"system", "release", "machine"}:
            raise ValueError("Invalid evidence")
        if not all(isinstance(v, str) and len(v) <= 256 for v in result.values()):
            raise ValueError("Invalid evidence")
        with self.lock, self.db:
            if self._read(key)["state"] != "running":
                raise ValueError("Invalid job state")
            self.db.execute("UPDATE jobs SET state='completed', evidence=? WHERE id=?", (json.dumps(result), key))
            self._audit(key, "completed")
            return self._read(key)

    def cancel(self, key):
        with self.lock, self.db:
            if self._read(key)["state"] != "ready":
                raise ValueError("Only queued jobs can be cancelled")
            self.db.execute("UPDATE jobs SET state='cancelled' WHERE id=?", (key,))
            self._audit(key, "cancelled")
            return self._read(key)

    def status(self, key):
        with self.lock:
            return self._read(key)

    def close(self):
        self.db.close()
