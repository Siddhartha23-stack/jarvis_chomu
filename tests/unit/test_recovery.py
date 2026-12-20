import tempfile
import unittest
from pathlib import Path
from packages.connectors.approved_files import create_file
from packages.security.approval import issue
from services.backend.jobs import Jobs

class RecoveryTests(unittest.TestCase):
    def test_restart_does_not_repeat_running_job(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "jobs.sqlite"
            jobs = Jobs(path)
            job = jobs.create()
            jobs.claim()
            jobs.close()
            recovered = Jobs(path)
            try:
                self.assertEqual(recovered.status(job["id"])["state"], "uncertain")
                self.assertIsNone(recovered.claim())
            finally:
                recovered.close()

    def test_approved_create_never_overwrites(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / "report.txt"
            action = {"tool": "file.create", "target": str(path), "text": "hello"}
            approval = issue(action, b"key", "nonce")
            used = set()
            create_file(directory, "report.txt", "hello", approval, b"key", used)
            self.assertEqual(path.read_text(), "hello")
            with self.assertRaises(PermissionError):
                create_file(directory, "report.txt", "hello", approval, b"key", used)
