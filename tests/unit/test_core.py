import unittest
from unittest.mock import patch
from packages.contracts.tasks import Task, State, authorize
from agent.windows.runtime.tools import execute
from services.backend.config import Settings
from services.backend.providers import answer, synthesize
from services.backend.store import AuditStore

class CoreTests(unittest.TestCase):
    def test_task_requires_evidence(self):
        task = Task.create()
        task.transition(State.RUNNING)
        task.transition(State.VERIFYING)
        with self.assertRaises(ValueError):
            task.transition(State.COMPLETED)
        task.transition(State.COMPLETED, evidence=True)
        with self.assertRaises(ValueError):
            task.transition(State.RUNNING)

    def test_policy_denies_unknown_and_stopped(self):
        self.assertFalse(authorize("shell"))
        with self.assertRaises(PermissionError):
            execute("system.info", stopped=True)
        self.assertIn("system", execute("system.info"))

    def test_provider_parsing(self):
        settings = Settings("token", "key", "model", "key", "voice")
        with patch("services.backend.providers.post", return_value=b'{"output":[{"type":"message","content":[{"type":"output_text","text":"hello"}]}],"usage":{"input_tokens":1}}'):
            self.assertEqual(answer(settings, "hi")[0], "hello")
        with patch("services.backend.providers.post", return_value=b"audio") as post:
            self.assertEqual(synthesize(settings, "hi"), b"audio")
            self.assertIn("text-to-speech/voice", post.call_args.args[0])

    def test_audit(self):
        store = AuditStore(":memory:")
        store.record("task", "created")
        self.assertEqual(store.connection.execute("SELECT event FROM audit").fetchone()[0], "created")
        store.close()
