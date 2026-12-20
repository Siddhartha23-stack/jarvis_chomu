"""Opt-in local memory with owner scope and expiry."""
from contextlib import closing
import sqlite3
import time
from uuid import uuid4

class Memory:
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS memory (id TEXT PRIMARY KEY, owner TEXT, text TEXT, expires REAL)")
            db.commit()

    def add(self, owner, text, *, enabled=False, ttl=86400):
        if not enabled or not owner or not 0 < ttl <= 2592000 or len(text) > 4000:
            raise PermissionError("Memory requires opt-in and bounded retention")
        key = str(uuid4())
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("INSERT INTO memory VALUES (?, ?, ?, ?)", (key, owner, text, time.time() + ttl))
            db.commit()
        return key

    def retrieve(self, owner):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("DELETE FROM memory WHERE expires <= ?", (time.time(),))
            rows = db.execute("SELECT id,text FROM memory WHERE owner=? ORDER BY expires LIMIT 100", (owner,)).fetchall()
            db.commit()
        return rows

    def forget(self, owner, key):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("DELETE FROM memory WHERE owner=? AND id=?", (owner, key))
            db.commit()
