"""Audit local Codex guides. --tests also executes the trusted lauren-verify suites."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2]


def run(*args):
    cmd = [sys.executable, "-I", "-B", "-X", "utf8", *args]
    result = subprocess.run(cmd, cwd=HOME, stdout=subprocess.PIPE, timeout=180)
    if result.returncode not in (0, 1) or not result.stdout.strip():
        raise ValueError(f"{args[0]} failed to report results (exit {result.returncode})")
    return result.returncode, json.loads(result.stdout)


def test_suites(status):
    pins = json.loads((HERE.parent / "assets" / "suite-ids.json").read_text("utf8"))
    for group in ("scripts", "tests"):
        ids = pins[group]
        if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids):
            raise ValueError(group)
        required = [v for name in ids for v in ("--require", name)]
        cmd = [HERE / "verify_suite.py", HERE.parent / group, "--count", str(len(ids))]
        rc, status[group] = run(*cmd, *required)
        yield rc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tests", action="store_true")
    args = parser.parse_args()
    status = {}
    try:
        code, guides = run(HERE / "check_guides.py", "--all")
        status["guides"] = dict(count=len(guides), errors=[g for g in guides if g["errors"]])
        route_code, routes = run(HERE / "check_routes.py", "--full")
        status["routes"] = routes
        codes = [code, route_code]
        if args.tests:
            codes.extend(test_suites(status))
        exit_code = 2 if any(rc not in (0, 1) for rc in codes) else max(codes)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        status["error"] = str(exc)
        exit_code = 2
    print(json.dumps(dict(passed=exit_code == 0, **status)))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

