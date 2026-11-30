"""Serve the MoveIt site from the repo root with caching disabled.

Usage:  python3 serve.py [port]
Default port 3000, bound to 0.0.0.0 so the Arena live preview can reach it.
The no-cache headers kill the "browser is serving the old file" class of bug
that plagued earlier sessions.
"""
import http.server
import os
import socketserver
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
ROOT = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


socketserver.TCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), Handler) as httpd:
    print(f"MoveIt serving {ROOT} on 0.0.0.0:{PORT} (no-cache)", flush=True)
    httpd.serve_forever()
