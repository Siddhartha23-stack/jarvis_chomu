"""Export task audit events without prompts or credentials."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("database")
    args = parser.parse_args()
    uri = Path(args.database).resolve(strict=True).as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        for seq, job, event, stamp in db.execute("SELECT seq,job_id,event,stamp FROM audit ORDER BY seq"):
            print(json.dumps({"sequence": seq, "job_id": job, "event": event, "timestamp": stamp}))

if __name__ == "__main__":
    main()
