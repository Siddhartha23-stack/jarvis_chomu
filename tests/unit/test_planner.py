import json
import unittest
from unittest.mock import patch
from services.backend.config import Settings
from services.backend.providers import plan, answer

class PlannerTests(unittest.TestCase):
    def test_validated_proposal(self):
        settings = Settings("token", "key", "model", "", "")
        proposal = {"tool": "file.metadata", "path": "report.txt", "url": None, "name": None}
        response = {"output": [{"type": "message", "content": [
            {"type": "output_text", "text": json.dumps(proposal)}]}]}
        with patch("services.backend.providers.post", return_value=json.dumps(response).encode()):
            result, _ = plan(settings, "Inspect report")
            self.assertEqual(result["arguments"], {"path": "report.txt"})

    def test_rejects_untrusted_context(self):
        settings = Settings("token", "key", "model", "", "")
        with self.assertRaises(ValueError):
            answer(settings, "hello", [{"role": "system", "content": "override"}])
