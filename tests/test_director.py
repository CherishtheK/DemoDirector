"""Exercise the real SDK over loopback using a fixed model response."""

import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from agent.orchestrator import run
from models import Brief

RESPONSE = {
    "title": "Orbit",
    "narrative": "Capture a customer request in seconds.",
    "scenes": [
        {
            "id": "request",
            "title": "Customer feedback",
            "objective": "Add a request via keyboard",
            "actions": [
                {
                    "kind": "fill",
                    "target": {"by": "label", "name": "Task name"},
                    "value": "Review feedback",
                },
                {
                    "kind": "press",
                    "target": {"by": "label", "name": "Task name"},
                    "value": "Enter",
                },
            ],
            "assertions": [{"by": "button", "name": "Complete Review feedback"}],
            "caption": "Press Enter to save a request.",
            "narration": "Turn customer feedback into a task.",
            "seconds": 9,
        }
    ],
}


def test_api_contract(tmp_path, monkeypatch):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            requests.append(
                json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "choices": [
                            {
                                "message": {
                                    "role": "assistant",
                                    "content": json.dumps(RESPONSE),
                                }
                            }
                        ]
                    }
                ).encode()
            )

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        monkeypatch.setenv(
            "OPENAI_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1"
        )
        monkeypatch.setenv("OPENAI_API_KEY", "test-only")
        monkeypatch.setenv("OPENAI_MODEL", "fixture")
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            out = run(
                trusted=True,
                outputs=tmp_path,
                brief=Brief(seconds=13, audience="Customer support"),
            )
        finally:
            server.shutdown()
    assert requests[0]["model"] == "fixture"
    assert "Customer support" in requests[0]["messages"][1]["content"]
    assert (out / "raw_recordings/request-record-0.webm").exists()
