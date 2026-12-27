"""Reproduce acknowledgement loss on synthetic files in a fresh directory. No network."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = b'{"operation":"order-7","amount":120}'
TARGET = "order-7.json"


def publish(path, data):
    with path.open("xb") as handle:
        handle.write(data)


def reconcile(path, unavailable=False):
    # Single writer, authoritative local storage, one stable key. Never overwrite.
    try:
        if unavailable:
            raise PermissionError
        seen = path.read_bytes()
    except FileNotFoundError:
        try:
            publish(path, PAYLOAD)
        except OSError:
            return "hold"
        return "create" if path.read_bytes() == PAYLOAD else "hold"
    except OSError:
        return "hold"
    return "reuse" if seen == PAYLOAD else "hold"


def snapshot(folder):
    return {p.name:p.read_bytes() for p in folder.iterdir()}


def require(value, message):
    if not value:
        raise ValueError(message)


def run_case(name, base):
    folder = base/name
    folder.mkdir()
    target = folder/TARGET
    trace = []

    def observe(action, phase):
        count = len(snapshot(folder))
        trace.append(dict(action=action, observed=dict(phase=phase, copies=["zero","one","two"][count])))

    try:
        if name == "absent":
            raise TimeoutError
        if name == "partial":
            with target.open("xb") as f:
                f.write(PAYLOAD[:9])
                raise TimeoutError
        publish(target, PAYLOAD if name != "conflict" else PAYLOAD.replace(b"120",b"121"))
        if name != "normal":
            raise TimeoutError
        observe("write_ok","done")
    except TimeoutError:
        if name in ("blind", "reused"):
            observe("lose_ack","unknown")

    before = snapshot(folder)
    if name == "blind":
        publish(folder/"other-id.json", PAYLOAD)
        decision = "append"
        observe("blind_retry","done")
    else:
        decision = reconcile(target, unavailable=name=="unavailable")
        if name == "reused" and decision == "reuse":
            observe("read_back","found")
            observe("reuse","done")
    after = snapshot(folder)
    exact = after == {TARGET:PAYLOAD}
    row = dict(decision=decision, records=len(after), exact=exact, unchanged=after==before,
               observations=[s["action"] for s in trace])
    if name == "blind":
        require(after == {TARGET:PAYLOAD, "other-id.json":PAYLOAD}, "missing_duplicate")
    elif name in ("absent","normal","reused"):
        require(exact and decision == ("create" if name=="absent" else "reuse"), "wrong_recovery")
        row["repeat"] = reconcile(target)
        require(row["repeat"]=="reuse" and snapshot(folder)==after, "unsafe_repeat")
    else:
        require(decision=="hold" and before==after and len(before)==1, "unsafe_write")
    if trace:
        log = base/(name+".json")
        log.write_text(json.dumps(trace), encoding="utf8")
        model = "blind-retry.json" if name=="blind" else "retry.json"
        result = subprocess.run([sys.executable,"-I","-B",str(ROOT/"scripts/statecheck.py"),
                                 str(ROOT/"assets"/model),"--trace",str(log)],
                                timeout=12, capture_output=True, stdin=subprocess.DEVNULL)
        output = json.loads(result.stdout)
        row["model_exit"] = result.returncode
        require(result.returncode==int(name=="blind") and output["trace"]==dict(matched=len(trace),terminal=True)
                and output["complete"] is True and output["passed"] is (name!="blind"), "trace_disagrees")
        if name=="blind":
            require(output["violations"]["duplicate"]["actions"]==row["observations"], "different_witness")
        row["trace_sha256"] = output["trace_sha256"]
    return row


def main():
    if len(sys.argv)>1:
        print("usage: replay_retry.py", file=sys.stderr)
        return 2
    try:
        with tempfile.TemporaryDirectory() as tmp:
            names = ("normal","blind","reused","absent","partial","conflict","unavailable")
            rows = {name:run_case(name, Path(tmp)) for name in names}
        print(json.dumps(dict(scope="local_fixture", passed=True, cases=rows)))
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(scope="local_fixture", passed=False,
                              error=str(exc) if type(exc) is ValueError else type(exc).__name__)))
        return 1


if __name__=="__main__":
    sys.exit(main())
