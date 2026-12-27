"""Exercise a trusted test app or HTTP endpoint from a strict JSON recipe."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import urlsplit

SKILL = Path(__file__).resolve().parents[1]
RUNTIME = SKILL.parents[1] / "runtimes/web-api-check"
LOCAL = {"localhost", "127.0.0.1", "::1"}
ROLES = {"button", "link", "heading", "status", "alert", "checkbox", "textbox", "tab",
         "menuitem", "option", "cell", "row", "dialog", "region", "paragraph", "listitem"}
STEPS = {"reload": set(), "fill": {"label", "value"}, "click": {"role", "name"},
         "value": {"label", "value"}, "text": {"role", "value"}}


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate keys")
    return obj


def read_request(path):
    if path == "-":
        raw = sys.stdin.buffer.read(131073)
    else:
        with open(path, "rb") as f:
            raw = f.read(131073)
    if len(raw) > 131072:
        raise ValueError("request too large")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def require(condition):
    if not condition:
        raise ValueError("invalid recipe")


def origin(url):
    require(isinstance(url, str) and 0 < len(url) <= 4096 and url.isascii()
            and not re.search(r"[\s\\#\x00-\x1f\x7f]", url))
    u = urlsplit(url)
    require(u.scheme in ("http", "https") and u.hostname and u.username is None
            and u.password is None and not u.netloc.endswith(":") and u.port != 0)
    require(u.hostname == "::1" or re.fullmatch("[a-zA-Z0-9.-]+", u.hostname))
    return u.scheme, u.hostname, u.port or (443 if u.scheme == "https" else 80)


def validate(mode, req, allowed, writes):
    require(isinstance(req, dict))
    target = origin(req.get("url"))
    if allowed:
        require(origin(allowed) == target and urlsplit(allowed).path in ("", "/")
                and not urlsplit(allowed).query)
    else:
        require(target[1] in LOCAL)
    timeout = req.get("timeout_ms", 8000)
    require(type(timeout) is int and 100 <= timeout <= 30000)
    common = {"url", "timeout_ms"}
    if mode == "api":
        require(set(req) <= common | {"method", "status", "json", "body"})
        require(type(req.get("status")) is int and 200 <= req["status"] <= 599)
        method = req.get("method", "GET")
        require((method == "GET" and "body" not in req) or
                (writes and method in ("POST", "PUT", "PATCH") and "body" in req))
        json.dumps(req, allow_nan=False)
        return
    require(set(req) <= common | {"browser", "steps"} and req.get("browser") in ("chrome","edge","both"))
    steps = req.get("steps")
    require(isinstance(steps, list) and 1 <= len(steps) <= 40)
    for step in steps:
        require(isinstance(step, dict) and isinstance(step.get("op"), str))
        op = step["op"]
        require(op in STEPS)
        keys = set(step) - {"op"}
        require(keys == STEPS[op] or (op == "text" and keys == {"role","name","value"}))
        for k in keys:
            require(isinstance(step[k], str) and len(step[k]) <= 2048 and
                    (step[k].strip() or (k == "value" and op in ("fill","value"))))
        if "role" in step:
            require(step["role"] in ROLES)
    require(steps[-1]["op"] in ("text", "value"))


def compare_json(res, expected, report):
    from http.client import IncompleteRead
    declared = res.length
    try:
        raw = res.read(1048577)
    except IncompleteRead:
        return dict(report, reason="incomplete_body")
    if len(raw) > 1048576:
        return dict(report, reason="body_too_large")
    if declared is not None and len(raw) != declared:
        return dict(report, reason="incomplete_body")
    try:
        parsed = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
        actual = json.dumps(parsed, sort_keys=True, allow_nan=False)
    except (ValueError, RecursionError):
        return dict(report, reason="invalid_json")
    report["json_checked"] = True
    if actual != json.dumps(expected, sort_keys=True, allow_nan=False):
        return dict(report, reason="json_mismatch")
    return dict(report, status="passed")


def api(req, timeout):
    import http.client as http
    scheme, host, port = origin(req["url"])
    url = urlsplit(req["url"])
    path = (url.path or "/") + ("?" + url.query if url.query else "")
    client = http.HTTPSConnection if scheme == "https" else http.HTTPConnection
    conn = client(host, port, timeout=timeout / 1000)
    body = json.dumps(req["body"], allow_nan=False).encode() if "body" in req else None
    headers = {"Accept":"application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    try:
        conn.request(req.get("method", "GET"), path, body=body, headers=headers)
        with conn.getresponse() as res:
            report = dict(status="failed", http_status=res.status, json_checked=False)
            if res.status != req["status"]:
                return dict(report, reason="http_status")
            if "json" in req:
                return compare_json(res, req["json"], report)
            return dict(report, status="passed")
    finally:
        conn.close()


def run_step(page, step, expect, timeout):
    op = step["op"]
    if op == "reload":
        response = page.reload(wait_until="domcontentloaded", timeout=timeout)
        if response is None or not response.ok:
            raise AssertionError("reload")
        return
    if "label" in step:
        loc = page.get_by_label(step["label"], exact=True)
    else:
        loc = page.get_by_role(step["role"], name=step.get("name"), exact=True)
    if op == "click":
        loc.click(timeout=timeout)
    elif op == "fill":
        loc.fill(step["value"], timeout=timeout)
    else:
        expect(loc).to_be_visible(timeout=timeout)
        if op == "text":
            expect(loc).to_have_text(step["value"], use_inner_text=True, timeout=timeout)
        else:
            expect(loc).to_have_value(step["value"], timeout=timeout)


def browser_run(pw, req, channel, timeout, writes):
    from playwright.sync_api import expect, TimeoutError as PlaywrightTimeout
    target = origin(req["url"])
    row = dict(channel=channel, status="error", completed=0, responses=0, console=0,
               console_errors=0, exceptions=0, http_errors=0, failed_requests=0, blocked=0)

    def intercept(route):
        request = route.request
        try:
            allowed = origin(request.url) == target and (writes or request.method in ("GET", "HEAD", "OPTIONS"))
        except ValueError:
            allowed = False
        if allowed:
            try:
                # Check each HTTP response before the browser can follow a redirect.
                response = route.fetch(max_redirects=0, timeout=timeout)
                try:
                    if not (300 <= response.status < 400 and response.headers.get("location")):
                        route.fulfill(response=response)
                        return
                finally:
                    response.dispose()
            except Exception:
                row["failed_requests"] += 1
        row["blocked"] += 1
        route.abort()

    def block_socket(socket):
        row["blocked"] += 1
        socket.close()

    def response(event):
        row["responses"] += 1
        row["http_errors"] += int(event["response"]["status"] >= 400)

    def log(event):
        row["console"] += 1
        row["console_errors"] += int(event["type"] in ("error", "assert"))

    def increment(key):
        row[key] += 1

    stage = "launch"
    try:
        with ExitStack() as resources:
            browser = pw.chromium.launch(channel=channel, headless=True, timeout=30000)
            resources.callback(browser.close)
            context = browser.new_context(accept_downloads=False, service_workers="block")
            resources.callback(context.close)
            stage = "devtools"
            context.route("**/*", intercept)
            context.route_web_socket("**/*", block_socket)
            page = context.new_page()
            page.set_default_timeout(timeout)
            cdp = context.new_cdp_session(page)
            version = cdp.send("Browser.getVersion")
            row.update(product=version["product"], protocol=version["protocolVersion"])
            if not row["product"].startswith("Edg/" if channel == "msedge" else "Chrome/"):
                raise RuntimeError("wrong channel")
            cdp.on("Network.responseReceived", response)
            cdp.on("Network.loadingFailed", lambda _: increment("failed_requests"))
            cdp.on("Runtime.consoleAPICalled", log)
            cdp.on("Runtime.exceptionThrown", lambda _: increment("exceptions"))
            cdp.send("Network.enable")
            cdp.send("Runtime.enable")
            stage = "navigate"
            res = page.goto(req["url"], wait_until="domcontentloaded")
            if res is None or not res.ok:
                raise AssertionError("navigation")
            for step in req["steps"]:
                stage = step["op"]
                run_step(page, step, expect, timeout)
                row["completed"] += 1
            stage = "diagnostics"
            row["nodes"] = cdp.send("Memory.getDOMCounters")["nodes"]
            if origin(page.url) != target or row["nodes"] <= 0 or not row["responses"]:
                raise AssertionError("no evidence")
            if any(row[k] for k in ("blocked","failed_requests","http_errors","console_errors","exceptions")):
                raise AssertionError("browser errors")
            row["status"] = "passed"
    except AssertionError:
        row.update(status="failed", reason="assertion", stage=stage)
    except PlaywrightTimeout:
        row.update(status="error", reason="timeout", stage=stage)
    except Exception as exc:
        row.update(status="error", reason=type(exc).__name__, stage=stage)
    return row


def ui(req, timeout, writes):
    from playwright.sync_api import sync_playwright
    channels = {"chrome":["chrome"], "edge":["msedge"], "both":["chrome", "msedge"]}
    with sync_playwright() as pw:
        rows = [browser_run(pw, req, ch, timeout, writes) for ch in channels[req["browser"]]]
    status = max((r["status"] for r in rows), key=["passed","failed","error"].index)
    return dict(status=status, runs=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["api","ui"])
    parser.add_argument("request", help="JSON file or - for stdin")
    parser.add_argument("--origin", help="pin one authorized http(s) origin, otherwise only loopback")
    parser.add_argument("--allow-write", action="store_true", help="enable modifying HTTP methods")
    args = parser.parse_args()
    start = time.perf_counter()
    try:
        req = read_request(args.request)
        validate(args.mode, req, args.origin, args.allow_write)
    except (ValueError, OSError, RecursionError):
        print('{"status":"error","reason":"invalid_input"}')
        return 2
    timeout = req.get("timeout_ms", 8000)
    try:
        report = api(req, timeout) if args.mode == "api" else ui(req, timeout, args.allow_write)
    except TimeoutError:
        report = dict(status="error", reason="timeout")
    except Exception as exc:
        report = dict(status="error", reason=type(exc).__name__)
    report["elapsed_ms"] = round((time.perf_counter() - start) * 1000)
    print(json.dumps(report))
    return ["passed","failed","error"].index(report["status"])


def launch():
    python = RUNTIME / "venv/Scripts/python.exe"
    if not python.is_file():
        print('{"status":"runtime_missing"}')
        return 2
    if Path(sys.executable).resolve() != python.resolve() or not sys.flags.isolated:
        return subprocess.run([str(python), "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()),
                               *sys.argv[1:]], check=False).returncode
    return main()


if __name__ == "__main__":
    raise SystemExit(launch())
