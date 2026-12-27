"""Real local HTTP and installed-browser tests, no outside accounts."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
import unittest

SKILL = Path(__file__).resolve().parents[1]
FORM = json.loads((SKILL / "assets/form.json").read_bytes())
API = json.loads((SKILL / "assets/api.json").read_bytes())
CLI = SKILL / "scripts/check.py"

HTML = b"""<!doctype html><meta charset=utf-8><title>Test</title>
<link rel=icon href="data:,"><label>Name<input id=who></label>
<button onclick="save()">Save</button><div role=status id=out>Ready</div>
<script>
const field = document.querySelector('#who');
field.value = localStorage.getItem('name') || '';
function save() {
  localStorage.setItem('name',field.value);
  document.querySelector('#out').textContent = 'Saved ' + field.value;
  console.log('SECRET');
}
</script>"""


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        self.server.events.append(path)
        body, kind, status = b'{"ready":true}', "application/json", 200
        if path in ("/", "/broken", "/error", "/external", "/send", "/exception", "/http-error"):
            body, kind = HTML, "text/html"
            if path == "/broken":
                body = HTML.replace(b"localStorage.setItem('name',field.value);", b"")
            if path == "/error":
                body = HTML + b"<script>console.error('SECRET')</script>"
            if path == "/external":
                body = HTML + b'<img src="http://127.0.0.1:1/SECRET">'
            if path == "/exception":
                body = HTML + b"<script>throw new Error('SECRET')</script>"
            if path == "/http-error":
                body = HTML + b'<img src="/missing">'
            if path == "/send":
                body = HTML + b"""<script>fetch('/write',{method:'POST', body:'{}'})
                .then(r=>out.textContent='Sent '+r.status)
                .catch(()=>out.textContent='Blocked')</script>"""
        elif path == "/slow":
            time.sleep(.5)
        elif path == "/redirect":
            status = 302
        elif path == "/bad":
            body = b'{"ready":false,"ready":true}'
        elif path == "/missing":
            status, body = 404, b"SECRET"
        self.send_response(status)
        if status == 302:
            self.send_header("Location", "/never")
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body) + (10 if path == "/partial" else 0)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
            self.server.events.append("disconnect:" + path)

    def do_POST(self):
        self.server.events.append("post" if self.path == "/echo" else "post:" + self.path)
        data = self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(201)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(data)


class Web(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        cls.server.events = []
        cls.url = "http://127.0.0.1:%d" % cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)
        if cls.thread.is_alive():
            raise RuntimeError("fixture did not stop")
        for event in cls.server.events:
            if event.startswith("disconnect:") and event != "disconnect:/slow":
                raise RuntimeError("unexpected disconnect from test client")

    def cli(self, op, spec, expected, *flags):
        p = subprocess.run([sys.executable, "-I", "-B", str(CLI), op, "-", *flags],
                           input=json.dumps(spec).encode(), capture_output=True, timeout=100)
        self.assertNotIn(b"SECRET", p.stdout + p.stderr)
        self.assertEqual(p.returncode, expected, (p.stdout, p.stderr[:500]))
        result = json.loads(p.stdout)
        self.assertEqual(result["status"], ["passed","failed","error"][expected])
        print(op, expected, p.stdout.decode().strip(), flush=True)
        return result

    def test_real_channels_and_isolation(self):
        results = self.cli("ui", dict(FORM, url=self.url+"/?token=SECRET"), 0)["runs"]
        self.assertEqual([r["product"].split("/")[0] for r in results], ["Chrome","Edg"])
        for row in results:
            self.assertEqual(row["completed"], len(FORM["steps"]))
            self.assertGreaterEqual(row["responses"], 2)
            self.assertGreaterEqual(row["console"], 1)
            self.assertGreater(row["nodes"], 0)
            self.assertTrue(row["protocol"])

    def test_reload_detects_lost_state(self):
        result = self.cli("ui", dict(FORM, url=self.url+"/broken", browser="edge", timeout_ms=2500), 1)
        self.assertEqual(result["runs"][0]["completed"], 5)

    def test_console_and_origin(self):
        for path, key in [("/error", "console_errors"), ("/external","blocked"),
                          ("/exception","exceptions"), ("/http-error","http_errors")]:
            row = self.cli("ui", dict(FORM, url=self.url+path, browser="chrome"), 1)["runs"][0]
            self.assertGreater(row[key], 0)

    def test_browser_write_guard(self):
        req = dict(url=self.url+"/send", browser="edge",
                   steps=[dict(op="text", role="status", value="Blocked")])
        row = self.cli("ui", req, 1)["runs"][0]
        self.assertEqual(row["blocked"], 1)
        self.assertEqual(row["completed"], 1)
        self.assertNotIn("post:/write", self.server.events)
        req["steps"][0]["value"] = "Sent 201"
        self.cli("ui", req, 0, "--allow-write")
        self.assertEqual(self.server.events.count("post:/write"), 1)

    def test_status_json_and_types(self):
        data = dict(API, url=self.url+"/health?token=SECRET")
        self.cli("api", data, 0)
        self.cli("api", dict(data, json={"ready":1}), 1)
        self.cli("api", dict(data, url=self.url+"/bad"), 1)
        self.cli("api", dict(data, url=self.url+"/missing"), 1)
        self.cli("api", dict(url=self.url+"/missing", status=404), 0)
        self.cli("api", dict(data, url=self.url+"/redirect"), 1)
        self.assertNotIn("/never", self.server.events)

    def test_timeout(self):
        r = self.cli("api", dict(API, url=self.url+"/slow", timeout_ms=100), 2)
        self.assertEqual(r["reason"], "timeout")

    def test_incomplete_response(self):
        r = self.cli("api", dict(API, url=self.url+"/partial"), 1)
        self.assertEqual(r["reason"], "incomplete_body")

    def test_pin_one_origin(self):
        req = dict(API, url=self.url+"/health")
        n = len(self.server.events)
        self.cli("api", req, 2, "--origin", "http://127.0.0.1:1")
        self.assertEqual(n, len(self.server.events))
        self.cli("api", req, 0, "--origin", self.url)
        self.assertEqual(n+1, len(self.server.events))

    def test_ui_redirect_and_error(self):
        req = dict(FORM, url=self.url+"/redirect", browser="chrome")
        report = self.cli("ui", req, 2)
        self.assertEqual(report["runs"][0]["blocked"], 1)
        self.assertNotIn("/never", self.server.events)

    def test_explicit_post(self):
        req = dict(url=self.url+"/echo", status=201, method="POST",
                   body={"ok":"SECRET"}, json={"ok":"SECRET"})
        self.cli("api", req, 2)
        self.assertNotIn("post", self.server.events)
        self.cli("api", req, 0, "--allow-write")
        self.assertEqual(self.server.events.count("post"), 1)

    def test_preflight(self):
        n = len(self.server.events)
        for url in ["file:///SECRET", "https://example.invalid/", "http://SECRET@localhost/",
                    "http://localhost:1234\\@example.invalid/"]:
            self.cli("api", dict(API, url=url), 2)
        for steps in [[], [{"op":"reload"}], [{"op":"js","value":"SECRET"}],
                      [{"op":"click","name":"Save","role":"button"}], FORM["steps"] + [{"op":"noop"}]]:
            self.cli("ui", dict(FORM, url=self.url, steps=steps), 2)
        self.cli("api", dict(API, url=self.url, timeout_ms=False), 2)
        self.assertEqual(n, len(self.server.events))


if __name__ == "__main__":
    unittest.main()
