"""Backend health endpoint tests."""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from services.backend.api.__main__ import HealthHandler


class HealthTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), HealthHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def test_health(self):
        with urlopen(self.url + "/health", timeout=3) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response)["status"], "ok")

    def test_unknown_path(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.url + "/unknown", timeout=3)
        self.assertEqual(error.exception.code, 404)
        error.exception.close()
