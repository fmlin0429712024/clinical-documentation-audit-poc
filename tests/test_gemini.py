"""Google's own library against a pretend Google: busy, then fine, or down for good. No account and no model needed."""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

genai = pytest.importorskip("google.genai")
from google.oauth2.credentials import Credentials

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))
import gemini

SCHEMA = {"type": "object", "properties": {"ok": {"type": "boolean"}}}


@pytest.fixture
def google(monkeypatch):
    """Answers with the status codes in `plan`, one per call, and keeps what it was sent."""
    plan, sent = [], []

    class Pretend(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            sent.append(json.loads(self.rfile.read(int(self.headers["content-length"]))))
            status = plan.pop(0) if plan else 200
            body = {"candidates": [{"content": {"role": "model", "parts": [{"text": '{"ok": true}'}]}}]} if status == 200 else {}
            self.send_response(status)
            self.send_header("content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())
    server = HTTPServer(("127.0.0.1", 0), Pretend)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    real = genai.Client

    def client(**options):
        options["http_options"].base_url = f"http://127.0.0.1:{server.server_port}"
        return real(credentials=Credentials(token="pretend"), **options)
    monkeypatch.setattr(gemini.genai, "Client", client)
    monkeypatch.setattr(gemini, "RETRY", gemini.RETRY.model_copy(update={"initial_delay": 0.01, "max_delay": 0.01}))
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "pretend")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    yield plan, sent
    server.shutdown()


def test_a_busy_moment_is_retried_and_the_schema_is_sent(google):
    plan, sent = google
    plan[:] = [503, 429]
    assert gemini.connect()("s", {}, SCHEMA) == {"ok": True}
    assert len(sent) == 3
    assert sent[-1]["generationConfig"]["responseJsonSchema"] == SCHEMA


def test_a_real_outage_stops_after_three_tries(google):
    plan, sent = google
    plan[:] = [503] * 9
    with pytest.raises(gemini.FAILURES):
        gemini.connect()("s", {}, SCHEMA)
    assert len(sent) == 3
