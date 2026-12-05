#!/usr/bin/env python3
"""Receive one form POST from panel_extract.js and save its text.

  python3 -I receive_post.py OUT_FILE      (run in the background, then run the JS)

Listens on 127.0.0.1:8765 only, saves the first POST, and exits. Any other request
gets an error and the wait goes on. After 300 seconds with no POST it says so and
exits with status 1.
"""
import http.server
import sys
import time
import urllib.parse

OUT = sys.argv[1]


class Handler(http.server.BaseHTTPRequestHandler):
    saved = False

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8")
        text = urllib.parse.parse_qs(body, keep_blank_values=True).get("t", [""])[0]
        with open(OUT, "w", encoding="utf-8") as f:
            f.write(text.replace("\r", ""))
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Transcript saved. You can close this tab.")
        print(f"saved {len(text)} characters to {OUT}", flush=True)
        Handler.saved = True

    def log_message(self, *args):
        pass


server = http.server.HTTPServer(("127.0.0.1", 8765), Handler)
deadline = time.time() + 300
while not Handler.saved and time.time() < deadline:
    server.timeout = max(0.1, deadline - time.time())
    server.handle_request()  # a GET or other stray request is answered with an error and ends nothing
if not Handler.saved:
    print("nothing was posted in 300 seconds; no file written", flush=True)
    sys.exit(1)
