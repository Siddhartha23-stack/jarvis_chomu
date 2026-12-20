import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from packages.contracts.capabilities import validate
from agent.windows.runtime.dispatch import dispatch
from services.backend.jobs import Jobs

class DispatchTests(unittest.TestCase):
    def test_scoped_metadata_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "report.txt").write_text("abc")
            jobs = Jobs()
            try:
                job = jobs.create("file.metadata", {"path": "report.txt"})
                claimed = jobs.claim()
                with patch.dict(os.environ, {"JARVIS_WORKSPACE": directory}):
                    evidence = dispatch(claimed["tool"], claimed["arguments"])
                self.assertEqual(evidence["size"], 3)
                self.assertEqual(jobs.complete(job["id"], evidence)["state"], "completed")
            finally:
                jobs.close()

    def test_rejects_traversal_and_unknown_tools(self):
        for tool, args in [("shell", {}), ("file.metadata", {"path": "../secret"}),
                           ("file.metadata", {"path": "C:\\secret"}), ("system.info", {"extra": "x"})]:
            with self.assertRaises(ValueError):
                validate(tool, args)

    def test_window_opt_in(self):
        with patch.dict(os.environ, {"JARVIS_ALLOW_WINDOW": "0"}):
            with self.assertRaises(PermissionError):
                dispatch("window.inspect", {})
