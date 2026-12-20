"""Local development audit store. No raw prompts or secrets are stored."""
import sqlite3

class AuditStore:
    def __init__(self, path):
        self.connection = sqlite3.connect(path)
        self.connection.execute("CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, task_id TEXT NOT NULL, event TEXT NOT NULL)")
        self.connection.commit()

    def record(self, task_id, event):
        with self.connection:
            self.connection.execute("INSERT INTO audit(task_id,event) VALUES (?,?)", (str(task_id), event))

    def close(self):
        self.connection.close()
