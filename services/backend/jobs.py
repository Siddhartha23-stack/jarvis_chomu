"""Durable read-only job queue. Interrupted jobs become uncertain on restart."""
import json
import sqlite3
from threading import Lock
from uuid import uuid4
from packages.contracts.capabilities import validate

class Jobs:
    def __init__(self, path=":memory:"):
        self.lock = Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS audit (seq INTEGER PRIMARY KEY, job_id TEXT, event TEXT, stamp TEXT DEFAULT CURRENT_TIMESTAMP)")
            self.db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, state TEXT NOT NULL, evidence TEXT)")
            columns = {row[1] for row in self.db.execute("PRAGMA table_info(jobs)")}
            if "tool" not in columns:
                self.db.execute("ALTER TABLE jobs ADD COLUMN tool TEXT NOT NULL DEFAULT 'system.info'")
                self.db.execute("ALTER TABLE jobs ADD COLUMN arguments TEXT NOT NULL DEFAULT '{}'")
            if "device" not in columns:
                self.db.execute("ALTER TABLE jobs ADD COLUMN device TEXT")
            self.db.execute("UPDATE jobs SET state='uncertain' WHERE state='running'")

    def _audit(self, key, event):
        self.db.execute("INSERT INTO audit(job_id,event) VALUES (?,?)", (key, event))

    def create(self, tool="system.info", arguments=None):
        arguments = {} if arguments is None else arguments
        validate(tool, arguments)
        with self.lock, self.db:
            key = str(uuid4())
            self.db.execute("INSERT INTO jobs(id,state,tool,arguments) VALUES (?, 'ready', ?, ?)",
                            (key, tool, json.dumps(arguments)))
            self._audit(key, "created")
            return self._read(key)

    def _read(self, key):
        row = self.db.execute("SELECT state,evidence,tool,arguments FROM jobs WHERE id=?", (key,)).fetchone()
        if not row:
            raise ValueError("Unknown job")
        result = {"id": key, "tool": row[2], "arguments": json.loads(row[3]), "state": row[0]}
        if row[1]:
            result["evidence"] = json.loads(row[1])
        return result

    def claim(self, device=None):
        with self.lock, self.db:
            row = self.db.execute("SELECT id FROM jobs WHERE state='ready' ORDER BY rowid LIMIT 1").fetchone()
            if not row:
                return None
            self.db.execute("UPDATE jobs SET state='running', device=? WHERE id=?", (device, row[0]))
            self._audit(row[0], "claimed")
            return self._read(row[0])

    def complete(self, key, result, device=None):
        if not isinstance(result, dict) or not result or len(json.dumps(result)) > 30000:
            raise ValueError("Invalid evidence")
        with self.lock, self.db:
            job = self._read(key)
            self._check_device(key, device)
            if job["state"] != "running":
                raise ValueError("Invalid job state")
            if job["tool"] == "system.info" and (set(result) != {"system", "release", "machine"} or
                not all(isinstance(v, str) and len(v) <= 256 for v in result.values())):
                raise ValueError("Invalid system evidence")
            self.db.execute("UPDATE jobs SET state='completed', evidence=? WHERE id=?", (json.dumps(result), key))
            self._audit(key, "completed")
            return self._read(key)

    def _check_device(self, key, device):
        row = self.db.execute("SELECT device FROM jobs WHERE id=?", (key,)).fetchone()
        if not row or row[0] != device:
            raise ValueError("Device mismatch")

    def fail(self, key, device=None):
        with self.lock, self.db:
            self._check_device(key, device)
            if self._read(key)["state"] != "running":
                raise ValueError("Invalid job state")
            self.db.execute("UPDATE jobs SET state='failed' WHERE id=?", (key,))
            self._audit(key, "failed")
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
