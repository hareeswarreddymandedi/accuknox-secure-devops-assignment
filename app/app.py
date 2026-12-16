#!/usr/bin/env python3
"""Secure microservice demo: stdlib-only HTTP service with health endpoints."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.environ.get("PORT", "8080"))
APP_NAME = os.environ.get("APP_NAME", "secure-app")
ENV = os.environ.get("ENV", "dev")


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok", "app": APP_NAME, "env": ENV})
        elif self.path == "/ready":
            self._send(200, {"ready": True})
        elif self.path == "/":
            self._send(200, {"service": APP_NAME, "version": "1.0.0"})
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):  # structured-ish access log
        print(json.dumps({"path": self.path, "method": self.command}))


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
