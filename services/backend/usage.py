"""Development usage ledger with a daily request ceiling."""
from datetime import datetime, timezone
from pathlib import Path
import os
import sqlite3
from contextlib import closing

def reserve(kind):
    limit = int(os.environ.get("JARVIS_DAILY_REQUEST_LIMIT", "20"))
    if limit < 1:
        raise ValueError("Invalid daily request limit")
    path = Path(os.environ.get("JARVIS_LEDGER_PATH", "runtime-data/usage.sqlite"))
    path.parent.mkdir(parents=True, exist_ok=True)
    day = datetime.now(timezone.utc).date().isoformat()
    with closing(sqlite3.connect(path, timeout=10)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS usage (day TEXT, kind TEXT)")
        db.execute("BEGIN IMMEDIATE")
        count = db.execute("SELECT COUNT(*) FROM usage WHERE day = ?", (day,)).fetchone()[0]
        if count >= limit:
            raise ValueError("Daily request ceiling reached")
        db.execute("INSERT INTO usage VALUES (?, ?)", (day, kind))
        db.commit()
