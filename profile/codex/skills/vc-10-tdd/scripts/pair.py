"""Compare two trusted Python artifacts through one approved adapter and a pinned JSON plan."""
import argparse
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def demand(ok, code):
    if not ok:
        raise ValueError(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pack(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("ascii")


def unique(pairs):
    data = dict(pairs)
    demand(len(data) == len(pairs), "duplicate_key")
    return data


def finite(text):
    value = float(text)
    demand(math.isfinite(value), "not_finite")
    try:
        exact = Decimal(text) == Decimal(repr(value))
    except InvalidOperation as exc:
        raise ValueError("precision") from exc
    demand(exact, "precision")
    return value


def decode(raw):
    demand(0 < len(raw) <= 262144, "size")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_float=finite, parse_constant=finite)


def read(path):
    demand(path.is_file(), "missing")
    with path.open("rb") as handle:
        data = handle.read(1048577)
    demand(0 < len(data) <= 1048576, "size")
    return data


def plan(raw, pin):
    demand(digest(raw) == pin, "plan_changed")
    data = decode(raw)
    demand(type(data) is dict and set(data) == {"cases"}, "schema")
    rows = data["cases"]
    demand(type(rows) is list and 2 <= len(rows) <= 16, "cases")
    targets, controls, inputs = [], [], set()
    for row in rows:
        demand(type(row) is dict and set(row) == {"id", "input", "before", "after"}, "keys")
        key = row["id"]
        demand(type(key) is str and re.fullmatch("[A-Za-z0-9_-]{1,64}", key), "id")
        demand(key not in targets + controls, "repeated_case")
        for part in ("input", "before", "after"):
            demand(type(row[part]) is dict and row[part], "observation")
        fixture = pack(row["input"])
        demand(fixture not in inputs, "duplicate_input")
        inputs.add(fixture)
        group = targets if pack(row["before"]) != pack(row["after"]) else controls
        group.append(key)
    demand(targets and controls, "need_control_and_change")
    return rows, targets, controls


def execute(driver, subject, fixture, timeout):
    allowed = {"PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "PATHEXT", "COMSPEC"}
    env = {k:v for k,v in os.environ.items() if k.upper() in allowed}
    args = [sys.executable, "-I", "-B", "-X", "utf8", str(driver), str(subject)]
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        env.update(TMP=tmp, TEMP=tmp, TMPDIR=tmp, HOME=tmp, USERPROFILE=tmp)
        proc = subprocess.run(args, cwd=tmp, input=fixture, env=env, stdout=out, stderr=err, timeout=timeout)
        out.seek(0)
        err.seek(0)
        demand(proc.returncode == 0 and not err.read(1), "driver_error")
        raw = out.read(262145)
    obj = decode(raw)
    demand(type(obj) is dict and obj, "empty_result")
    return pack(obj)


def run(a):
    demand(1 <= a.timeout <= 60, "timeout")
    paths = {key:getattr(a,key).resolve(strict=True) for key in ("driver","before","after","plan")}
    demand(all(paths[k].suffix == ".py" for k in ("driver", "before", "after")), "python_only")
    raw = read(paths["plan"])
    rows, targets, controls = plan(raw, a.pin)

    def snapshot():
        return {key:digest(read(p)) for key,p in paths.items()}

    marks = snapshot()
    demand(marks["plan"] == a.pin, "plan_changed")
    demand(len(set(marks.values())) == 4, "same_file")
    runs = []
    report = dict(scope="paired_observations", sha256=marks, targets=targets, controls=controls, runs=runs)
    for stage in ("before","after"):
        for row in rows:
            demand(snapshot() == marks, "changed")
            fixture = pack(row["input"])
            actual = execute(paths["driver"], paths[stage], fixture, a.timeout)
            demand(snapshot() == marks, "changed")
            expected = pack(row[stage])
            runs.append(dict(stage=stage, case=row["id"], input_sha256=digest(fixture),
                             expected_sha256=digest(expected), actual_sha256=digest(actual)))
            if actual != expected:
                return 1, dict(report, stage=stage, case=row["id"], reason="observation_mismatch")
    demand(len(runs) == 2 * len(rows), "incomplete")
    return 0, report


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("plan", type=Path)
    for name in ("driver", "before", "after"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--pin", required=True)
    p.add_argument("--timeout", type=int, default=15)
    args = p.parse_args()
    try:
        code, data = run(args)
    except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as exc:
        reason = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        code, data = 2, dict(error=reason)
    print(json.dumps(dict(data, passed=code == 0)))
    return code


if __name__ == "__main__":
    sys.exit(main())
