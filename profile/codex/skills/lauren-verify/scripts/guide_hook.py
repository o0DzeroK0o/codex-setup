"""Opt-in only. Never execute patch text or commands from event data."""
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
CHECK = Path(__file__).with_name("check_guides.py")


def main():
    try:
        event = json.loads(sys.stdin.buffer.read(2_000_001).decode("utf8"))
        if not isinstance(event, dict):
            raise ValueError()
        if (event.get("hook_event_name") != "PostToolUse"
                or event.get("tool_name") != "apply_patch"
                or event.get("cwd") != str(ROOT) or Path.cwd() != ROOT):
            return 0
        data = event.get("tool_input")
        patch = data.get("command") if isinstance(data, dict) else data
        if not isinstance(patch, str):
            raise ValueError()
        names = set()
        for line in patch.splitlines():
            match = re.fullmatch(r"\*\*\* (?:Update File|Add File|Move to|Delete File): (.+)", line)
            if not match:
                continue
            name = match[1].replace("\\", "/").removeprefix(ROOT.as_posix() + "/").removeprefix("./")
            if re.fullmatch(r"AGENTS\.md|skills/[a-z0-9_-]+/SKILL\.md", name):
                names.add(name)
        if not names:
            return 0
        result = subprocess.run([sys.executable, "-I", "-B", "-S", CHECK, *sorted(names)],
                                cwd=ROOT, capture_output=True, timeout=8)
        if result.returncode == 0:
            print(json.dumps({"systemMessage": "Guide lint OK: " + ", ".join(sorted(names))[:500]}))
            return 0
        reason = "Guide lint failed" if result.returncode == 1 else "Guide check unavailable"
        print(reason + ". Run check_guides.py for " + ", ".join(sorted(names))[:500]
              + " and recheck after correction.", file=sys.stderr)
    except (ValueError, OSError, subprocess.TimeoutExpired, RecursionError):
        print("Cannot check guide event. Run guide lint manually.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
