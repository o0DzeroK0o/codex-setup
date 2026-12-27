"""Check a trusted unittest suite against an independently approved count and required IDs."""
import argparse
from collections import Counter
import contextlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


class Observations(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.successes = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.successes.append(test.id())


def observe(directory, pattern):
    result = Observations()
    with contextlib.redirect_stdout(sys.stderr):
        suite = unittest.TestLoader().discover(directory, pattern=pattern)
        suite.run(result)
    return dict(ran=result.testsRun, successes=result.successes, skipped=len(result.skipped),
                errors=len(result.errors), failures=len(result.failures),
                unexpected_successes=len(result.unexpectedSuccesses),
                expected_failures=len(result.expectedFailures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--pattern", default="test_*.py")
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--require", action="append", required=True, metavar="TEST_ID")
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    required = set(args.require)
    if not args.directory.is_dir() or not args.pattern or any(c in args.pattern for c in "/\\"):
        parser.error("supply a local directory and a filename pattern")
    if (len(required) != len(args.require) or args.count < len(required)
            or not all(x.strip() == x and x for x in required) or not 1 <= args.timeout <= 86400):
        parser.error("check count, unique test IDs and timeout in seconds")
    try:
        worker = [sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()),
                  "--_observe", str(args.directory.resolve()), args.pattern]
        proc = subprocess.run(worker, timeout=args.timeout, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
        if proc.returncode:
            raise ValueError("test runner exited early")
        data = json.loads(proc.stdout)
        ids = Counter(data.pop("successes"))
        missing = sorted(required - ids.keys())
        repeated = sorted(k for k, n in ids.items() if n > 1)
        clean = all(data[key] == 0 for key in ("errors", "failures", "skipped", "expected_failures",
                                               "unexpected_successes"))
        passed = clean and args.count == data["ran"] == len(ids) and not missing and not repeated
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps(dict(passed=False, error=type(exc).__name__, scope="unittest")))
        return 2
    print(json.dumps(dict(passed=passed, scope="unittest", expected=args.count, successful_ids=sorted(ids),
                          missing_success=missing, duplicates=repeated, **data)))
    return 0 if passed else 1


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--_observe":
        print(json.dumps(observe(*sys.argv[2:])))
    else:
        raise SystemExit(main())
