"""Servidor local para probar la app + /api/prospector sin Vercel.

    python3 scripts/dev_server.py        ->  http://localhost:8787

Lee el .env de la raíz. Sin SUPABASE_SERVICE_ROLE_KEY usa una base SQLite local (.local/).
"""
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "api"))
from _lib import router  # noqa: E402


class Dev(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def _api(self):
        q = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
        n = int(self.headers.get("content-length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}") if n else {}
        headers = {k.lower(): v for k, v in self.headers.items()}
        status, payload = router.handle(self.command, q, body, headers, self.client_address[0])
        out = json.dumps(payload, ensure_ascii=False, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        p = urlparse(self.path).path
        if p.startswith("/api/prospector"):
            return self._api()
        if p.startswith("/api/_lib") or p.startswith("/.env") or p.startswith("/.local"):
            self.send_error(404)
            return
        if "." not in os.path.basename(p) and p != "/" and os.path.exists(os.path.join(ROOT, p.lstrip("/") + ".html")):
            self.path = p + ".html" + (("?" + urlparse(self.path).query) if urlparse(self.path).query else "")
        return super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path.startswith("/api/prospector"):
            return self._api()
        self.send_error(404)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8787"))
    print("http://localhost:%d" % port)
    ThreadingHTTPServer(("127.0.0.1", port), Dev).serve_forever()
