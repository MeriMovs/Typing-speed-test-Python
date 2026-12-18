"""The server for the browser version of the game.

It runs on your own computer and serves the game page, the tips page, texts
and scores. Texts and scores are shared with the terminal version.
"""

import json
import random
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from typing_speed.scores import (
    SCORES_FILE,
    is_valid_score,
    load_scores,
    save_score,
    top_scores,
)
from typing_speed.texts import TEXTS_BY_LANGUAGE, minute_text

STATIC_FOLDER = Path(__file__).with_name("static")
PAGE_FILE = STATIC_FOLDER / "game.html"
TIPS_FILE = STATIC_FOLDER / "tips.html"
HOST = "127.0.0.1"  # Only this computer can reach the server.
PORT = 8000
MAX_BODY_SIZE = 1024  # A score is tiny; anything bigger is refused.

# Saving reads the file and writes it back, so only one request may do it at
# a time.
scores_lock = threading.Lock()


class GameHandler(BaseHTTPRequestHandler):
    """Answers the browser's requests. A new handler is made for each one.

    GET  /             the game page
    GET  /tips         the "How to type faster" page
    GET  /api/text     a text to type: ?level=Easy&lang=en&mode=minute
    GET  /api/scores   the best scores
    POST /api/scores   save a score: {"level": ..., "wpm": ..., "accuracy": ...}
    """

    # Tests point this at a temporary file, so real scores are not touched.
    scores_path = SCORES_FILE

    def do_GET(self):
        """Send a page, a text or the scores."""
        url = urlparse(self.path)
        if url.path == "/":
            self.send_body(PAGE_FILE.read_bytes(), "text/html; charset=utf-8")
        elif url.path == "/tips":
            self.send_body(TIPS_FILE.read_bytes(), "text/html; charset=utf-8")
        elif url.path == "/api/text":
            # parse_qs gives a list for every name, so take the first value.
            query = parse_qs(url.query)
            level = query.get("level", [""])[0]
            language = query.get("lang", ["en"])[0]
            texts = TEXTS_BY_LANGUAGE.get(language, {}).get(level)
            if texts and query.get("mode") == ["minute"]:
                self.send_json({"text": minute_text(texts)})
            elif texts:
                self.send_json({"text": random.choice(texts)})
            else:
                self.send_json({"error": "Unknown level or language"}, 400)
        elif url.path == "/api/scores":
            self.send_json(top_scores(load_scores(self.scores_path)))
        else:
            self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        """Check a score from the browser and save it."""
        if urlparse(self.path).path != "/api/scores":
            self.send_json({"error": "Not found"}, 404)
            return

        # Browsers will not let other websites send this content type here,
        # so a page you happen to visit cannot add fake scores.
        if self.headers.get_content_type() != "application/json":
            self.send_json({"error": "Expected JSON"}, 415)
            return

        score = self.read_json()
        if not isinstance(score, dict) or not is_valid_score(
                score.get("level"), score.get("wpm"), score.get("accuracy")):
            self.send_json({"error": "Invalid score"}, 400)
            return

        with scores_lock:
            new_record = save_score(score["level"], score["wpm"],
                                    score["accuracy"], self.scores_path)
        self.send_json({"new_record": new_record})

    def read_json(self):
        """Return the request's JSON body, or None if it cannot be read."""
        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return None
        if not 0 <= size <= MAX_BODY_SIZE:
            return None
        try:
            return json.loads(self.rfile.read(size))
        except ValueError:
            return None

    def send_json(self, data, status=200):
        """Send data as a JSON answer."""
        body = json.dumps(data).encode()
        self.send_body(body, "application/json", status)

    def send_body(self, body, content_type, status=200):
        """Send a complete answer: status, headers, then the body."""
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        """Keep the terminal quiet while the game is running."""


def create_server():
    """Use the usual port, or any free one if something else has taken it."""
    try:
        return ThreadingHTTPServer((HOST, PORT), GameHandler)
    except OSError:
        return ThreadingHTTPServer((HOST, 0), GameHandler)


def main():
    """Start the server, open the game in the browser, and run until Ctrl+C."""
    server = create_server()
    url = f"http://{HOST}:{server.server_port}/"
    print(f"Typing Speed Test is running at {url}")
    print("Press Ctrl+C to stop.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
