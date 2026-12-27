"""Check the observable output of a short-lived CLI command."""

import argparse
import codecs
import json
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stdout-line", action="append", default=[])
    parser.add_argument("--exact", action="store_true", help="Require both streams in order without extra lines.")
    parser.add_argument("--stderr-line", action="append", default=[])
    parser.add_argument("--exit-code", type=int, default=0)
    parser.add_argument("--timeout", type=int, default=30, metavar="SECONDS")
    parser.add_argument("--encoding", default="utf-8", help="Encoding of the product output")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="Executable and arguments after --")
    args = parser.parse_args()
    if args.command[:1] != ["--"] or len(args.command) < 2:
        parser.error("put the executable and its arguments after --")
    if args.exact and any("\n" in s or "\r" in s for s in args.stdout_line + args.stderr_line):
        parser.error("use separate options for separate lines")
    if not any(line.strip() for line in args.stdout_line + args.stderr_line):
        parser.error("specify at least one observable --stdout-line or --stderr-line")
    if not 1 <= args.timeout <= 86400:
        parser.error("--timeout must be in 1..86400 seconds")
    try:
        codecs.lookup(args.encoding)
        "check".encode(args.encoding).decode(args.encoding)
    except (ValueError, LookupError, TypeError):
        parser.error("use a valid text encoding")

    try:
        result = subprocess.run(
            args.command[1:], stdin=subprocess.DEVNULL, capture_output=True, timeout=args.timeout
        )
        checks = []
        for stream, expected in (("stdout", args.stdout_line), ("stderr", args.stderr_line)):
            if args.exact:
                output = getattr(result, stream).decode(args.encoding).replace("\r\n", "\n")
                actual = output.removesuffix("\n").split("\n") if output else []
                checks.append(dict(stream=stream, mode="exact", found=actual == expected,
                                   expected_count=len(expected), actual_count=len(actual)))
                continue
            if expected:
                lines = getattr(result, stream).decode(args.encoding).splitlines()
                for line in expected:
                    found = line in lines
                    checks.append({"stream": stream, "line": line, "found": found})
                    if found:
                        lines.remove(line)
    except (OSError, subprocess.TimeoutExpired, ValueError, LookupError) as error:
        print(json.dumps({"passed": False, "error": str(error)}))
        return 2

    passed = result.returncode == args.exit_code and all(check["found"] for check in checks)
    print(json.dumps({
        "passed": passed,
        "expected_exit": args.exit_code,
        "actual_exit": result.returncode,
        "checks": checks,
    }, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
