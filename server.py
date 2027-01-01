"""Local-only read-only replay, using deterministic in-memory examples."""
import hashlib
import secrets
import subprocess
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from flow import ROUTE, project_card

# id, project, title, completed gates, exception
SAMPLES = [
    ("OR-01", "Orbit", "观测窗口排序", 0, ""),
    ("OR-02", "Orbit", "星图坐标标注", 1, ""),
    ("OR-03", "Orbit", "夜间主题对比度", 3, ""),
    ("OR-04", "Orbit", "轨道预测缓存", 2, "return"),
    ("OR-05", "Orbit", "星历时间校准", 2, "old"),
    ("OR-06", "Orbit", "观测报告导出", 5, ""),
    ("LU-01", "Lumen", "镜头参数预设", 4, ""),
    ("LU-02", "Lumen", "色温校正曲线", 2, "conflict"),
    ("LU-03", "Lumen", "光照场景切换", 2, ""),
    ("LU-04", "Lumen", "测光误差提示", 1, ""),
]


def fixture(key, project, title, completed, case):
    version = hashlib.sha1(("fixture-" + key).encode()).hexdigest()
    events = []

    def add(stage, status, sha=version):
        events.append(dict(kind=ROUTE[stage], status=status, candidate_sha=sha,
                           timestamp=f"2025-01-10T09:{stage * 10:02d}:00Z"))

    for i in range(completed):
        add(i, "accepted")
    if case == "old":
        add(2, "accepted", "0" * 40)
    if case in ("return", "conflict"):
        add(2, "changes_requested")
    if case == "conflict":
        add(2, "accepted")
    return dict(id=key, project=project, title=title, current_candidate_sha=version,
                lifecycle={"inferred_progress": {"evidence": events}})


def snapshot():
    rows = []
    for args in SAMPLES:
        card = fixture(*args)
        gate, state, action = project_card(card)
        rows.append(dict(id=card["id"], project=card["project"], title=card["title"],
                         version=card["current_candidate_sha"], gate=gate,
                         state=state, action=action,
                         events=card["lifecycle"]["inferred_progress"]["evidence"]))
    return rows


class Handler(BaseHTTPRequestHandler):
    def local(self):
        port = self.server.server_port
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_POST(self):
        role = self.server.reviewer
        if self.path != "/api/review" or not role:
            return self.send_error(405)
        if (not self.local() or self.headers.get("Origin") != "http://" + self.headers["Host"]
                or self.headers.get_content_type() != "application/json"
                or not secrets.compare_digest(self.headers.get("Authorization", "").encode(),
                                              ("Bearer " + self.server.token).encode())):
            return self.send_error(403)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                return self.send_error(400)
            data = json.loads(self.rfile.read(length))
            if (not isinstance(data, dict) or set(data) != {"id", "version", "decision", "note"}
                    or not all(isinstance(v, str) for v in data.values())):
                return self.send_error(400)
            self.server.bridge.review(data["id"], data["version"], role, data["decision"], data["note"])
        except (ValueError, OSError, KeyError, subprocess.SubprocessError):
            return self.send_error(409)
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        if not self.local():
            return self.send_error(403)
        if self.path in ("/", "/goalpilot.html"):
            page = "goalpilot.html" if self.path == "/goalpilot.html" else "index.html"
            body = Path(__file__).with_name(page).read_bytes()
            content_type = "text/html"
        elif self.path == "/api/board":
            bridge = self.server.bridge
            body = json.dumps(bridge.rows() if bridge else snapshot(), ensure_ascii=False).encode()
            content_type = "application/json"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Bridge-Mode", "demo" if not self.server.bridge else
                         "mock" if self.server.bridge.config.get("demo") else "live")
        self.send_header("X-Bridge-Role", self.server.reviewer or "")
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; connect-src 'self'; script-src 'unsafe-inline'; "
                         "style-src 'unsafe-inline'; img-src data:; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def make_server(port, bridge=None, reviewer=None):
    if reviewer and (not bridge or reviewer not in ("pm", "tech", "owner")):
        raise ValueError("invalid reviewer")
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.bridge = bridge
    server.reviewer = reviewer
    server.token = secrets.token_urlsafe(32) if reviewer else None
    return server


def serve(port, bridge=None, reviewer=None, worker=None):
    with make_server(port, bridge, reviewer) as server:
        print(f"Agent Bridge  http://127.0.0.1:{server.server_port}", flush=True)
        if reviewer:
            print(f"Local {reviewer} session token (keep private): {server.token}", flush=True)
        if worker:
            from threading import Thread
            Thread(target=worker, daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8792)
