"""Revocable, expiring user sessions for a single-tenant deployment."""
from contextlib import closing
import sqlite3
import time
import secrets
from services.backend.identity import hashed
import hmac

def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS sessions (digest TEXT PRIMARY KEY, actor TEXT NOT NULL, expires REAL NOT NULL, revoked INTEGER NOT NULL DEFAULT 0)")
    db.commit()
    return db

def issue(path, actor, ttl=3600):
    if not actor or not 0 < ttl <= 86400:
        raise ValueError("Invalid session")
    token = secrets.token_urlsafe(32)
    with closing(connect(path)) as db:
        db.execute("INSERT INTO sessions(digest,actor,expires) VALUES (?,?,?)",
                   (hashed(token), actor, time.time() + ttl))
        db.commit()
    return token

def authenticate(path, token):
    with closing(connect(path)) as db:
        row = db.execute("SELECT actor,expires,revoked FROM sessions WHERE digest=?",
                         (hashed(token),)).fetchone()
    return row[0] if row and not row[2] and row[1] > time.time() else None

def revoke(path, token):
    with closing(connect(path)) as db:
        db.execute("UPDATE sessions SET revoked=1 WHERE digest=?", (hashed(token),))
        db.commit()
