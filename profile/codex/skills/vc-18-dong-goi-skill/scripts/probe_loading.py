"""Check explicit Codex app-server Skill attachment on a synthetic fixture only."""
import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import queue
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time

NAME = "demo-school"
DESC = "Synthetic class roster fixture."
STOP = "end-of-local-attachment-probe"
CASES = {
    "explicit": "$demo-school sample",
    "plain": "Translate the sentence about a class.",
    "translated_name": 'Translate: "demo-school sample"',
    "missing": "$missing-sample sample",
    "mention": "$demo-school sample",
    "quoted": 'Translate: "$demo-school sample"',
}
EXPECTED = dict(explicit=1, plain=0, translated_name=0, missing=0, mention=None, quoted=None)


def guide(marker):
    return f"---\nname: {NAME}\ndescription: {DESC}\n---\n\nFixture only. {marker}\n"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def observe(body, path, source, prompt):
    items = body.get("input") if isinstance(body, dict) else None
    require(isinstance(items, list) and items, "missing input")
    texts = []
    for item in items:
        require(isinstance(item, dict) and item.get("type") == "message" and
                isinstance(item.get("content"), list), "invalid message")
        for part in item["content"]:
            require(isinstance(part, dict) and part.get("type") == "input_text" and
                    isinstance(part.get("text"), str), "invalid part")
            texts.append((item.get("role"), part["text"].replace("\r\n", "\n")))
    catalog = [s for role, s in texts if role == "developer" and NAME in s]
    require(len(catalog) == 1, "catalog missing or ambiguous")
    require(texts.count(("user", prompt)) == 1, "unexpected prompt")
    blocks = [(role, s) for role, s in texts if "<skill>" in s or "Fixture only." in s]
    require(len(blocks) <= 1, "duplicate attachments")
    expected = f"<skill>\n<name>{NAME}</name>\n<path>{path}</path>\n{source}\n</skill>"
    if blocks:
        require(blocks == [("user", expected)], "unexpected attachment")
    return dict(attachments=len(blocks), description_in_catalog=DESC in catalog[0])


def check_stop(turn, expected_id, calls):
    require(calls == 1, "expected one local request")
    require(turn["id"] == expected_id and turn["status"] == "failed", "unexpected completion")
    error = turn.get("error")
    require(isinstance(error, dict) and STOP in error.get("message", ""), "unrelated failure")


def environment(root, parent):
    keep = {"PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC", "SYSTEMDRIVE"}
    env = {k: v for k, v in parent.items() if k.upper() in keep}
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP"):
        env[key] = str(root)
    env.update(CODEX_HOME=str(root / "config"), NO_PROXY="127.0.0.1,localhost",
               HTTP_PROXY="http://127.0.0.1:1", HTTPS_PROXY="http://127.0.0.1:1")
    return env


class Sink(BaseHTTPRequestHandler):
    timeout = 4

    def log_message(self, *_):
        pass

    def do_POST(self):
        self.connection.settimeout(4)
        try:
            require(self.path == "/v1/responses" and "Authorization" not in self.headers, "unexpected request")
            size = int(self.headers.get("Content-Length", "0"))
            require(0 < size < 2_000_000 and not self.server.rows, "unexpected volume")
            obs = observe(json.loads(self.rfile.read(size)), *self.server.case)
        except (ValueError, OSError, TypeError, RecursionError):
            obs = None
        self.server.rows.append(obs)
        self.send_response(400)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(dict(error=dict(message=STOP, type="invalid_request_error"))).encode())


def prepare(root, port):
    home = root / "config"
    path = home / "skills" / NAME / "SKILL.md"
    path.parent.mkdir(parents=True)
    source = guide(secrets.token_hex(12))
    path.write_bytes(source.encode())
    (root / "project").mkdir()
    (home / "config.toml").write_text(f"""model_provider = "localprobe"
model = "local-test"
sandbox_mode = "read-only"
approval_policy = "never"
web_search = "disabled"
[analytics]
enabled = false
[model_providers.localprobe]
name = "LocalProbe"
base_url = "http://127.0.0.1:{port}/v1"
wire_api = "responses"
request_max_retries = 0
stream_max_retries = 0
""", encoding="utf8")
    return path, source


class Client:
    def __init__(self, process):
        self.proc = process
        self.messages = queue.Queue()
        self.seq = 0
        self.deadline = time.monotonic() + 50
        self.reader = threading.Thread(target=self.listen, daemon=True)
        self.reader.start()

    def listen(self):
        try:
            for line in self.proc.stdout:
                self.messages.put(json.loads(line))
        finally:
            self.messages.put({})

    def receive(self, predicate):
        while True:
            remaining = self.deadline - time.monotonic()
            require(remaining > 0, "timeout")
            row = self.messages.get(timeout=remaining)
            require(row and "error" not in row, "closed or RPC error")
            require("id" not in row or "method" not in row, "unexpected server request")
            if predicate(row):
                return row

    def request(self, method, **params):
        msg = dict(method=method, params=params)
        self.seq += 1
        if method != "initialized":
            msg["id"] = self.seq
        self.proc.stdin.write((json.dumps(msg) + "\n").encode())
        self.proc.stdin.flush()
        if "id" in msg:
            return self.receive(lambda row: row.get("id") == self.seq)["result"]


@contextmanager
def connection(binary, root, env, *, cwd=None):
    project = root / "project" if cwd is None else cwd
    with subprocess.Popen([binary, "app-server", "--listen", "stdio://"], cwd=project,
                          env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as process:
        client = Client(process)
        try:
            yield client
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(timeout=5)
                raise
            client.reader.join(timeout=2)
    require(process.returncode == 0 and not client.reader.is_alive(), "client shutdown")


def drive(client, sink, project, path, source):
    client.request("initialize", clientInfo=dict(name="local_skill_probe", version="1.0"))
    client.request("initialized")
    data = client.request("skills/list", cwds=[project], forceReload=True)["data"]
    require(len(data) == 1 and data[0]["cwd"] == project and not data[0]["errors"], "bad inventory")
    hits = [s for s in data[0]["skills"] if s["name"] == NAME]
    require(len(hits) == 1 and hits[0]["enabled"] is True and Path(hits[0]["path"]) == path, "skill unavailable")
    out = []
    for label, prompt in CASES.items():
        started = client.request("thread/start", cwd=project, ephemeral=True, modelProvider="localprobe",
                                 model="local-test", sandbox="read-only")
        require(started["modelProvider"] == "localprobe" and started["model"] == "local-test", "provider mismatch")
        thread = started["thread"]["id"]
        items = [dict(type="text", text=prompt)]
        if label == "explicit":
            items.append(dict(type="skill", path=str(path), name=NAME))
        sink.case = (path, source, prompt)
        sink.rows = []
        turn = client.request("turn/start", threadId=thread, input=items)["turn"]
        end = client.receive(lambda row: row.get("method") == "turn/completed")["params"]
        require(end["threadId"] == thread, "thread mismatch")
        check_stop(end["turn"], turn["id"], len(sink.rows))
        obs = sink.rows[0]
        require(obs is not None, "invalid capture " + label)
        out.append(dict(case=label, expected=EXPECTED[label], **obs))
    return out


def run(cli):
    require(cli in ("codex.exe", "codex.cmd"), "unsupported binary")
    require(len(EXPECTED) == 6 and CASES.keys() == EXPECTED.keys(), "incomplete cases")
    binary = shutil.which(cli)
    if not binary:
        raise FileNotFoundError(cli)
    with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Sink) as sink:
        root = Path(tmp).resolve()
        env = environment(root, os.environ)
        path, source = prepare(root, sink.server_port)
        version = subprocess.check_output([binary, "--version"], cwd=root, env=env,
                                          stderr=subprocess.DEVNULL, timeout=10).decode().strip()
        sink.rows, sink.case = [], (path, source, "")
        worker = threading.Thread(target=sink.serve_forever, args=(0.1,), daemon=True)
        worker.start()
        try:
            with connection(binary, root, env) as client:
                rows = drive(client, sink, str(root / "project"), path, source)
        finally:
            sink.shutdown()
            worker.join()
    require(len(rows) == 6 and {row["case"] for row in rows} == EXPECTED.keys(), "incomplete observations")
    ok = all(r["expected"] is None or r["attachments"] == r["expected"] for r in rows)
    return dict(scope="synthetic_skill_attachment", passed=ok, cli=version, observations=rows,
                model_ran=False, implicit_selection_verified=False, stop="intentional_local_400")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", choices=("codex.exe", "codex.cmd"), default="codex.exe")
    opts = parser.parse_args()
    try:
        result = run(opts.cli)
    except (OSError, ValueError, KeyError, TypeError, queue.Empty, subprocess.SubprocessError) as exc:
        reason = str(exc) if type(exc) is ValueError else type(exc).__name__
        print(json.dumps(dict(passed=False, blocked=reason)))
        return 2
    print(json.dumps(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
