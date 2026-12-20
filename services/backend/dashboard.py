"""Read-only development dashboard metrics."""
from contextlib import closing
from pathlib import Path
import os
import sqlite3

def snapshot():
    path = Path(os.environ.get("JARVIS_LEDGER_PATH", "runtime-data/usage.sqlite"))
    counts = {}
    if path.is_file():
        with closing(sqlite3.connect(path)) as db:
            counts = dict(db.execute("SELECT kind, COUNT(*) FROM usage GROUP BY kind"))
    return {"provider_requests": counts, "daily_request_limit":
            int(os.environ.get("JARVIS_DAILY_REQUEST_LIMIT", "20"))}
