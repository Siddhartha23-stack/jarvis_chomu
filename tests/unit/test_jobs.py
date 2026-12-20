import unittest
from services.backend.jobs import Jobs

class JobTests(unittest.TestCase):
    def test_read_only_job_lifecycle(self):
        jobs = Jobs()
        job = jobs.create()
        self.assertEqual(jobs.claim()["id"], job["id"])
        self.assertIsNone(jobs.claim())
        with self.assertRaises(ValueError):
            jobs.complete(job["id"], {})
        result = jobs.complete(job["id"], {"system": "Windows", "release": "11", "machine": "AMD64"})
        self.assertEqual(result["state"], "completed")
        with self.assertRaises(ValueError):
            jobs.complete(job["id"], result["evidence"])

    def test_cancel_prevents_claim(self):
        jobs = Jobs()
        job = jobs.create()
        jobs.cancel(job["id"])
        self.assertIsNone(jobs.claim())
