import tempfile
import unittest
from pathlib import Path
from services.backend import sessions
from services.backend.jobs import Jobs

class SessionTests(unittest.TestCase):
    def test_session_revocation(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "sessions.sqlite"
            token = sessions.issue(db, "owner")
            self.assertEqual(sessions.authenticate(db, token), "owner")
            sessions.revoke(db, token)
            self.assertIsNone(sessions.authenticate(db, token))

    def test_job_bound_to_claiming_device(self):
        jobs = Jobs()
        try:
            job = jobs.create()
            jobs.claim("device-a")
            evidence = {"system": "Windows", "release": "11", "machine": "AMD64"}
            with self.assertRaises(ValueError):
                jobs.complete(job["id"], evidence, "device-b")
            self.assertEqual(jobs.complete(job["id"], evidence, "device-a")["state"], "completed")
        finally:
            jobs.close()
