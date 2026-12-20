"""Revocable device credentials stored as hashes."""
from contextlib import closing
import hashlib
import hmac
import secrets
import sqlite3
from uuid import UUID

def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS devices (id TEXT PRIMARY KEY, digest TEXT NOT NULL, revoked INTEGER NOT NULL DEFAULT 0)")
    db.commit()
    return db

def hashed(token):
    return hashlib.sha256(token.encode()).hexdigest()

def enroll(path, device_id):
    device_id = str(UUID(str(device_id)))
    token = secrets.token_urlsafe(32)
    with closing(connect(path)) as db:
        db.execute("INSERT INTO devices(id,digest) VALUES (?,?)", (device_id, hashed(token)))
        db.commit()
    return token

def revoke(path, device_id):
    with closing(connect(path)) as db:
        db.execute("UPDATE devices SET revoked=1 WHERE id=?", (str(UUID(str(device_id))),))
        db.commit()

def authenticate(path, device_id, token):
    try:
        device_id = str(UUID(str(device_id)))
    except ValueError:
        return False
    with closing(connect(path)) as db:
        row = db.execute("SELECT digest,revoked FROM devices WHERE id=?", (device_id,)).fetchone()
    return bool(row and not row[1] and hmac.compare_digest(row[0], hashed(token)))
