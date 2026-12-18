from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .demo import load_demo
from .errors import DemoParseError, PlayerNotFound
from .report import build_report, report_dict
from .roster import roster

REPO_ROOT = Path(__file__).resolve().parents[2]
WEB_DIR = REPO_ROOT / "web"
DEMO_DIRS = [REPO_ROOT / "demos", REPO_ROOT / "tests" / "fixtures"]

_demo_cache: dict[str, object] = {}

_CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
}


def _get_demo(path: str):
    if path not in _demo_cache:
        _demo_cache[path] = load_demo(path)
    return _demo_cache[path]


def _list_demos() -> list[dict]:
    out = []
    for d in DEMO_DIRS:
        if d.is_dir():
            for f in sorted(d.glob("*.dem")):
                out.append({"name": f.name, "path": str(f)})
    return out


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silencia o log ruidoso padrão
        pass

    def _send_json(self, obj, status=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, rel: str):
        target = (WEB_DIR / rel).resolve()
        if WEB_DIR not in target.parents and target != WEB_DIR or not target.is_file():
            self.send_error(404)
            return
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", _CONTENT_TYPES.get(target.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        route = parsed.path
        q = parse_qs(parsed.query)

        if route == "/" or route == "/index.html":
            return self._send_file("index.html")
        if route in ("/styles.css", "/app.js"):
            return self._send_file(route.lstrip("/"))

        if route == "/api/demos":
            return self._send_json({"demos": _list_demos()})

        if route == "/api/players":
            path = q.get("demo", [""])[0]
            try:
                players = roster(_get_demo(path))
            except (DemoParseError, PlayerNotFound, FileNotFoundError) as e:
                return self._send_json({"error": str(e)}, status=400)
            return self._send_json(
                {"players": [{"steamid": p.steamid, "name": p.name} for p in players]}
            )

        if route == "/api/report":
            path = q.get("demo", [""])[0]
            who = q.get("player", [""])[0]
            try:
                rep = build_report(_get_demo(path), who)
            except (DemoParseError, PlayerNotFound, FileNotFoundError) as e:
                return self._send_json({"error": str(e)}, status=400)
            return self._send_json(report_dict(rep))

        self.send_error(404)


def main(argv: list[str] | None = None) -> int:
    port = 8008
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"coachcs web em http://127.0.0.1:{port}  (Ctrl+C para parar)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nparando…")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
