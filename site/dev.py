#!/usr/bin/env python3
"""Live preview: rebuilds the site whenever a file in site/ changes and reloads the browser.

    python site/dev.py              opens http://localhost:8000
    python site/dev.py 3000         another port
    python site/dev.py --no-open    don't open a browser
"""
import http.server, pathlib, subprocess, sys, threading, time, webbrowser

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "out"
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
PORT = int(ARGS[0]) if ARGS else 8000
OPEN_BROWSER = "--no-open" not in sys.argv
WATCH = [ROOT / "build.py", ROOT / "home.html", ROOT / "favicon.svg", ROOT / "assets", ROOT / "images"]

version, error = 0, ""
changed = threading.Condition()

RELOAD_JS = """<script>(()=>{const s=new EventSource('/__reload');let v=null;
s.onmessage=e=>{if(v!==null&&e.data!==v)location.reload();v=e.data};})();</script>"""


def snapshot():
    files = {}
    for p in WATCH:
        for f in ([p] if p.is_file() else p.rglob("*")):
            if f.is_file():
                files[f] = f.stat().st_mtime
    return files


def build():
    global version, error
    r = subprocess.run([sys.executable, str(ROOT / "build.py")], cwd=ROOT, capture_output=True, text=True)
    error = r.stderr.strip() if r.returncode else ""
    print(time.strftime("%H:%M:%S"), "build failed:\n" + error if error else "rebuilt", flush=True)
    with changed:
        version += 1
        changed.notify_all()


def watch():
    last = snapshot()
    while True:
        time.sleep(0.4)
        now = snapshot()
        if now != last:
            last = now
            build()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(OUT), **kw)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path == "/__reload":
            return self.stream_reloads()
        path = self.path.split("?")[0].split("#")[0].rstrip("/") or "/index"
        page = OUT / (path.lstrip("/") + ".html")
        is_page = page.is_file() or "." not in path.rsplit("/", 1)[-1]
        if is_page:
            return self.send_page(page)
        super().do_GET()

    def send_page(self, page):
        if error:
            html = f"<body style='background:#111;color:#f66;font:14px monospace;padding:24px'><h2>Build failed</h2><pre>{error.replace('<', '&lt;')}</pre>"
            status = 500
        elif page.is_file():
            html, status = page.read_text(encoding="utf-8"), 200
        else:
            html, status = "<h1>404</h1>", 404
        html = html.replace("</body>", RELOAD_JS + "</body>") if "</body>" in html else html + RELOAD_JS
        data = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def stream_reloads(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        try:
            while True:
                self.wfile.write(f"data: {version}\n\n".encode())
                self.wfile.flush()
                with changed:
                    changed.wait(timeout=15)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass


if __name__ == "__main__":
    build()
    threading.Thread(target=watch, daemon=True).start()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    server.daemon_threads = True
    url = f"http://localhost:{PORT}"
    print(f"Live preview at {url}  (edit files in site/, the page reloads itself; Ctrl+C to stop)")
    if OPEN_BROWSER:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
