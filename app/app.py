"""Sample service. Standard library only, so the image has no dependencies to patch.

Replace this file with your own app. Keep two things: listen on $PORT, and answer 200 on /healthz.
"""
import json
import os
import signal
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = os.environ.get("APP_VERSION", "dev")
ENVIRONMENT = os.environ.get("APP_ENV", "local")


class Handler(BaseHTTPRequestHandler):
    server_version = "app"
    sys_version = ""

    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/healthz":
            self._send(200, {"status": "ok"})
        elif self.path == "/":
            self._send(200, {"service": "sample", "version": VERSION, "env": ENVIRONMENT})
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        # One JSON line per request; health checks are skipped to keep the log readable.
        path = getattr(self, "path", "")
        if path != "/healthz":
            print(json.dumps({"path": path, "msg": fmt % args}), flush=True)


def make_server(port):
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


def main():
    server = make_server(int(os.environ.get("PORT", "8080")))
    # ECS sends SIGTERM before stopping a task: finish in-flight requests, then exit.
    signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown).start())
    print(json.dumps({"msg": "listening", "port": server.server_port, "version": VERSION}), flush=True)
    server.serve_forever()
    server.server_close()


if __name__ == "__main__":
    main()
