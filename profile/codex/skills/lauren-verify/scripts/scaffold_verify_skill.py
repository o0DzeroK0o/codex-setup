"""Scaffold a lean repo-local verification skill (Launch -> Doctor -> Drive -> Evidence -> Cleanup)."""

import argparse
import json
from pathlib import Path
import re
import sys

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 2


def render_skill_md(name):
    return f"""---
name: {name}
description: "Verify the app through its real entry point using Launch -> Doctor -> Drive -> Evidence -> Cleanup."
---

# {name}

Use the project root as the working directory. Resolve `scripts/verify.py` relative to this Skill. Record the real entry point, expected observation, control and data reset in [the flow map](references/flow-map.md). Use [the runner](scripts/verify.py) for a trusted short-lived CLI only.

1. **Launch** — Identify the authorized target. Start a long-running service separately only if needed. The command hint is never executed.
2. **Doctor** — Run `python -B <runner> doctor` or `python -B <runner> doctor --executable <program>`. This checks only executable availability.
3. **Drive** — Exercise the real flow. For CLI use `python -B <runner> run --stdout-line "EXPECTED" -- PROGRAM ARG` with a meaningful expected full line. Supply arguments explicitly. Keep secrets out of hints, arguments and evidence.
4. **Evidence** — Compare a positive case and a control on the same revision. Exit 0 means the selected checks matched, 1 means a mismatch, 2 means setup or execution failed. Only run can verify behavior. For UI or APIs, use the actual approved driver and observe state separately.
   For fixed output, add `--exact` before `--`. Declare every line of each stream in order. A presence check alone allows extra lines, including later errors.
5. **Cleanup** — Restore only owned resources, even on failure. The default cleanup reports an empty inventory and performs no application cleanup.
"""


def render_verify_py(name, app_cmd):
    return f'"""Short-lived CLI verification for {name}."""\nDEFAULT_APP_CMD = {app_cmd!r}\nSKILL = {name!r}\n' + r"""
import argparse
import json
import codecs
import os
import shlex
import shutil
import subprocess


def emit(phase, code, **fields):
    print(json.dumps(dict(skill=SKILL, phase=phase, passed=code == 0,
                          behavior_verified=phase == "run" and code == 0, **fields), indent=2))
    return code


def drive(args):
    if args.command[:1] != ["--"] or len(args.command) < 2 or not (1 <= args.timeout <= 86400):
        return emit("run", 2, error="Set timeout to 1..86400 seconds and supply -- PROGRAM ARG")
    pairs = [("stdout", args.stdout_line), ("stderr", args.stderr_line)]
    if args.exact and any("\n" in s or "\r" in s for s in args.stdout_line + args.stderr_line):
        return emit("run", 2, error="Use separate options for separate lines")
    if not any(line.strip() for _, items in pairs for line in items):
        return emit("run", 2, error="Specify at least one observable nonblank output line")
    try:
        codecs.lookup(args.encoding)
        "check".encode(args.encoding).decode(args.encoding)
    except (ValueError, LookupError, TypeError):
        return emit("run", 2, error="Use a valid text encoding")
    try:
        child = subprocess.run(args.command[1:], stdin=subprocess.DEVNULL, capture_output=True,
                               timeout=args.timeout, shell=False)
        checks = []
        for stream, wanted in pairs:
            if args.exact:
                output = getattr(child, stream).decode(args.encoding).replace("\r\n", "\n")
                actual = output.removesuffix("\n").split("\n") if output else []
                checks.append(dict(stream=stream, mode="exact", found=actual == wanted,
                                   expected_count=len(wanted), actual_count=len(actual)))
                continue
            if not wanted:
                continue
            lines = getattr(child, stream).decode(args.encoding).splitlines()
            for line in wanted:
                found = line in lines
                checks.append(dict(stream=stream, line=line, found=found))
                if found:
                    lines.remove(line)
    except (OSError, ValueError, LookupError, subprocess.TimeoutExpired) as exc:
        return emit("run", 2, error=type(exc).__name__, errno=getattr(exc, "errno", None))
    ok = child.returncode == args.exit_code and all(c["found"] for c in checks)
    return emit("run", int(not ok), expected_exit=args.exit_code,
                actual_exit=child.returncode, checks=checks, cwd=os.getcwd())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="phase", required=True)
    doctor = sub.add_parser("doctor", help="Resolve an executable without starting it.")
    doctor.add_argument("--executable")
    run = sub.add_parser("run", help="Assert exact lines and exit status of an explicit command.")
    run.add_argument("--stdout-line", action="append", default=[])
    run.add_argument("--exact", action="store_true", help="Require both streams in order without extra lines.")
    run.add_argument("--stderr-line", action="append", default=[])
    run.add_argument("--timeout", type=int, default=30)
    run.add_argument("--exit-code", type=int, default=0)
    run.add_argument("--encoding", default="utf8")
    run.add_argument("command", nargs=argparse.REMAINDER)
    sub.add_parser("cleanup", help="No persistent resources are managed by this driver.")
    args = parser.parse_args()
    if args.phase == "run":
        return drive(args)
    if args.phase == "cleanup":
        return emit("cleanup", 0, cleaned=[], scope="runner-owned only, no persistent resources")
    try:
        hint = shlex.split(DEFAULT_APP_CMD, posix=os.name != "nt") if not args.executable else []
        executable = args.executable or (hint[0].strip(chr(34) + chr(39)) if hint else "")
        path = shutil.which(executable) if executable else None
    except (ValueError, OSError):
        path = None
    if not path:
        return emit("doctor", 2, error="Executable not found. Specify --executable PROGRAM")
    return emit("doctor", 0, app_cmd=DEFAULT_APP_CMD, executable=path, scope="executable lookup only")


if __name__ == "__main__":
    raise SystemExit(main())
"""


def render_flow_map(name):
    return f"""# Flow map · {name}

Replace each placeholder with a project-specific observation before claiming success. Capture the tested revision and working directory. Rerun after edits.

| Flow | Starting data | Entry and action | Expected observation | Negative control | Reset |
| --- | --- | --- | --- | --- | --- |
| Doctor | Tool on PATH | `doctor --executable python` | Path resolves only | Missing program exits 2 | None |
| Real user case | Fill fixture | Record exact authorized action | Check UI, saved state or a full output line | Change one input and predict failure | Restore owned fixture |

Runner self-check only, from the Skill directory

    python -B scripts/verify.py run --stdout-line ready -- python -c "print('ready')"

Replace the expected line with `other` to verify exit 1. No application behavior is proven by these demonstrations. Use a project driver for persistent processes, remote state or timing-sensitive UI.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Skill directory name (lowercase letters, digits, hyphens)")
    parser.add_argument("--output-dir", required=True, help="Parent directory where <name>/ will be created")
    parser.add_argument("--app-cmd", default="", help="Non-secret hint recorded for doctor lookup only. Never executed.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned files as JSON without writing")
    parser.add_argument("--force", action="store_true", help="Allow overwriting existing files in target directory")
    args = parser.parse_args()

    if not NAME_RE.fullmatch(args.name):
        return fail(f"invalid skill name {args.name!r}; expected ^[a-z0-9][a-z0-9-]{{0,63}}$")

    output_dir = Path(args.output_dir).resolve()
    target_dir = (output_dir / args.name).resolve()
    if not target_dir.is_relative_to(output_dir) or target_dir == output_dir:
        return fail(f"unsafe target directory for name {args.name!r}")

    files = {
        target_dir / "SKILL.md": render_skill_md(args.name),
        target_dir / "scripts" / "verify.py": render_verify_py(args.name, args.app_cmd),
        target_dir / "references" / "flow-map.md": render_flow_map(args.name),
    }

    for path in files:
        if path.resolve() != path or (output_dir / args.name) != target_dir:
            return fail(f"refusing redirected path: {path}")
        if path.exists() and (not path.is_file() or path.stat().st_nlink != 1):
            return fail(f"refusing non-regular or shared file: {path}")

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "target_dir": str(target_dir),
            "files": [str(p) for p in files],
        }, indent=2))
        return 0

    if target_dir.exists() and not args.force:
        return fail(f"target already exists: {target_dir} (use --force to overwrite)")

    try:
        for path, content in files.items():
            if path.exists() and not args.force:
                return fail(f"file already exists: {path} (use --force to overwrite)")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    except OSError as exc:
        return fail(str(exc))

    print(json.dumps({
        "dry_run": False,
        "target_dir": str(target_dir),
        "files": [str(p) for p in files],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
