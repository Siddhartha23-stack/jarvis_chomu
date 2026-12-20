import json
import os
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4
from services.backend.api.__main__ import HealthHandler
from agent.windows.runtime import make_heartbeat
from agent.windows.runtime.tools import execute

class AgentFlowTests(unittest.TestCase):
    def test_authenticated_read_only_round_trip(self):
        device = uuid4()
        with patch.dict(os.environ, {"JARVIS_DEV_TOKEN": "test-token", "JARVIS_DEVICE_ID": str(device)}):
            server = ThreadingHTTPServer(("127.0.0.1", 0), HealthHandler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            def post(path, payload, token="test-token"):
                request = Request("http://127.0.0.1:" + str(server.server_port) + path,
                    json.dumps(payload).encode(), {"Authorization": "Bearer " + token,
                    "Content-Type": "application/json"})
                with urlopen(request, timeout=3) as response:
                    return json.load(response)
            try:
                with self.assertRaises(HTTPError) as error:
                    post("/jobs/create", {}, "wrong")
                error.exception.close()
                job = post("/jobs/create", {})["job"]
                heartbeat = make_heartbeat(device).to_dict()
                claimed = post("/jobs/claim", heartbeat)["job"]
                self.assertEqual(claimed["id"], job["id"])
                result = post("/jobs/complete", {"id": job["id"], "heartbeat": heartbeat,
                              "evidence": execute(claimed["tool"])})["job"]
                self.assertEqual(result["state"], "completed")
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
