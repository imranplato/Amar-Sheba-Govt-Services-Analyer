#!/usr/bin/env python3
"""Fake RAG service for testing the backend's POST /api/ask without the real RAG.

Speaks the same protocol as the real RAG: POST /ask with {"question": "..."}
returns the RAG's JSON answer. Only the Python standard library is used.

Run (from the backend folder):
    python tools/fake_rag.py                 # 127.0.0.1:8000, like the real RAG
    python tools/fake_rag.py --port 8010     # if the real RAG is using 8000

Put one of these triggers anywhere in the question to choose the behaviour:
    [[slow]]     answers normally after --slow seconds (default 15)
    [[hang]]     never answers (until --hang seconds, default 3600)
    [[error]]    500 with a JSON error body
    [[empty]]    200 with an empty body
    [[badjson]]  200 with a body that is not valid JSON
    [[abstain]]  200 with a valid "I don't know" answer (abstained: true)
Anything else gets a normal grounded answer that echoes the question.

The question is never printed or logged; only its length and the trigger.
"""

import argparse
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TRIGGERS = ("slow", "hang", "error", "empty", "badjson", "abstain")
MAX_BODY = 64 * 1024


def detect_language(text: str) -> str:
    """Rough guess, enough for a fake: Bangla script, mixed, or Latin."""
    bangla = sum(1 for ch in text if "ঀ" <= ch <= "৿")
    latin = sum(1 for ch in text if ch.isascii() and ch.isalpha())
    if bangla and latin:
        return "mixed"
    if bangla:
        return "bn"
    return "banglish" if any(w in text.lower() for w in ("koto", "ki", "kivabe", "kothay")) else "en"


def normal_answer(question: str) -> dict:
    return {
        "answer": (
            "**Fake RAG answer.** This is test data, not real guidance.\n\n"
            f"You asked a question of {len(question)} characters. "
            "The fee for an NID card is shown here as an example [E1]."
        ),
        "language": detect_language(question),
        "service": "nid_registration",
        "sources": [
            {
                "marker": "[E1]",
                "source_title": "Fake source (test data)",
                "source_url": "https://example.com/fake-source",
                "published_date": None,
                "authority_level": 4,
            }
        ],
        "confidence": 0.82,
        "grounded": True,
        "abstained": False,
    }


def abstain_answer(question: str) -> dict:
    return {
        "answer": "I could not find a reliable answer to this in the official sources.",
        "language": detect_language(question),
        "service": None,
        "sources": [],
        "confidence": 0.12,
        "grounded": False,
        "abstained": True,
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "FakeRAG/1.0"
    slow_seconds = 15.0
    hang_seconds = 3600.0

    def log_message(self, fmt, *args):  # keep the default access log quiet
        pass

    def _send(self, status: int, body: bytes, content_type: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        if self.path == "/health":
            self._json(200, {"status": "ok", "fake": True})
        else:
            self._json(404, {"detail": "Not found"})

    def do_POST(self):
        if self.path != "/ask":
            self._json(404, {"detail": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if length < 0 or length > MAX_BODY:
            self._json(413, {"detail": "Body too large"})
            return
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            question = data.get("question", "")
            if not isinstance(question, str):
                raise ValueError
        except (ValueError, json.JSONDecodeError, AttributeError):
            self._json(422, {"detail": "Body must be {\"question\": \"...\"}"})
            return

        trigger = next((t for t in TRIGGERS if f"[[{t}]]" in question), "none")
        print(f"fake-rag: /ask length={len(question)} trigger={trigger}", file=sys.stderr, flush=True)

        if trigger == "slow":
            time.sleep(self.slow_seconds)
            self._json(200, normal_answer(question))
        elif trigger == "hang":
            time.sleep(self.hang_seconds)
            self._json(200, normal_answer(question))
        elif trigger == "error":
            self._json(500, {"detail": "Fake internal error"})
        elif trigger == "empty":
            self._send(200, b"")
        elif trigger == "badjson":
            self._send(200, b'{"answer": "this JSON never ends", "sources": [')
        elif trigger == "abstain":
            self._json(200, abstain_answer(question))
        else:
            self._json(200, normal_answer(question))


def main() -> None:
    parser = argparse.ArgumentParser(description="Fake RAG for testing POST /api/ask.")
    parser.add_argument("--host", default="127.0.0.1", help="bind address (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="port (default 8000, like the real RAG)")
    parser.add_argument("--slow", type=float, default=15.0, help="seconds [[slow]] waits (default 15)")
    parser.add_argument("--hang", type=float, default=3600.0, help="seconds [[hang]] waits (default 3600)")
    args = parser.parse_args()

    Handler.slow_seconds = args.slow
    Handler.hang_seconds = args.hang
    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    httpd.daemon_threads = True  # Ctrl+C does not wait for [[hang]] requests
    print(f"fake-rag listening on http://{args.host}:{args.port}  (triggers: "
          + " ".join(f"[[{t}]]" for t in TRIGGERS) + ")", file=sys.stderr, flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
