"""Loopback development API. Protected routes require a development token."""
import hmac
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from services.backend.config import Settings
from services.backend.devices import validate_heartbeat
from services.backend.usage import reserve
from services.backend.jobs import Jobs
from services.backend.providers import answer, synthesize

class HealthHandler(BaseHTTPRequestHandler):
    settings = None
    jobs = Jobs()

    def log_message(self, format, *args):
        pass

    def send_body(self, status, body, content_type="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.send_body(200, {"status": "ok", "service": "jarvis-backend"})
        else:
            self.send_body(404, {"error": "Not found"})

    def do_POST(self):
        settings = self.settings or Settings.from_env()
        token = self.headers.get("Authorization", "")
        if not settings.token or not hmac.compare_digest(token.encode(), ("Bearer " + settings.token).encode()):
            self.send_body(401, {"error": "Unauthorized"})
            return
        if self.path not in ("/chat", "/speech", "/heartbeat", "/jobs/create", "/jobs/claim", "/jobs/complete", "/jobs/cancel", "/jobs/status"):
            self.send_body(404, {"error": "Not found"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16000:
                raise ValueError("Invalid request size")
            self.connection.settimeout(10)
            payload = json.loads(self.rfile.read(size))
            if self.path.startswith("/jobs/"):
                if self.path == "/jobs/create":
                    result = self.jobs.create()
                elif self.path == "/jobs/claim":
                    validate_heartbeat(payload)
                    result = self.jobs.claim()
                elif self.path == "/jobs/complete":
                    validate_heartbeat(payload["heartbeat"])
                    result = self.jobs.complete(payload["id"], payload["evidence"])
                elif self.path == "/jobs/cancel":
                    result = self.jobs.cancel(payload["id"])
                else:
                    result = self.jobs.status(payload["id"])
                self.send_body(200, {"job": result})
                return
            if self.path == "/heartbeat":
                self.send_body(200, {"accepted_device": validate_heartbeat(payload)})
                return
            text = payload.get("text")
            if not isinstance(text, str) or not text.strip() or len(text) > 4000:
                raise ValueError("Text must contain 1–4000 characters")
            if self.path == "/chat":
                reserve("chat")
                reply, usage = answer(settings, text)
                self.send_body(200, {"text": reply, "usage": usage})
            else:
                reserve("speech")
                self.send_body(200, synthesize(settings, text), "audio/mpeg")
        except (ValueError, TypeError, AttributeError, KeyError):
            self.send_body(400, {"error": "Invalid request or provider not configured"})
        except (URLError, TimeoutError, OSError, KeyError):
            self.send_body(502, {"error": "Provider unavailable"})

def main():
    with ThreadingHTTPServer(("127.0.0.1", 8000), HealthHandler) as server:
        print("JARVIS development API on http://127.0.0.1:8000")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    main()
