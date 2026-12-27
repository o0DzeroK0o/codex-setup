"""Check evidence for one exact command in a saved, single-turn Codex exec JSONL file."""
import hashlib
import json
from pathlib import Path
import re
import sys

LIMIT = 4 * 1024 * 1024


class Unverified(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Unverified(reason)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def reject_constant(_):
    raise ValueError


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse(data):
    events = []
    for line in data.splitlines():
        row = json.loads(line.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)
        if not isinstance(row, dict) or not isinstance(row.get("type"), str):
            raise ValueError
        events.append(row)
    return events


def commands(events):
    require(len(events) >= 3 and events[0]["type"] == "thread.started"
            and events[1]["type"] == "turn.started"
            and events[-1]["type"] == "turn.completed", "incomplete_turn")
    thread = events[0].get("thread_id")
    require(isinstance(thread, str) and thread.strip(), "missing_thread")
    pending, seen, results = {}, set(), []
    for event in events[2:-1]:
        phase = event["type"]
        require(phase in ("item.started", "item.completed"), "unexpected_event")
        item = event.get("item")
        if not isinstance(item, dict):
            raise ValueError
        key = item.get("id")
        if not isinstance(key, str) or not key.strip():
            raise ValueError
        kind = item.get("type")
        if kind == "agent_message":
            require(phase == "item.completed" and key not in seen, "unexpected_message")
            seen.add(key)
            continue
        require(kind == "command_execution", "unsupported_item")
        cmd = item.get("command")
        if not isinstance(cmd, str) or not cmd.strip():
            raise ValueError
        if phase == "item.started":
            require(key not in seen and item.get("status") == "in_progress"
                    and item.get("exit_code") is None, "bad_start")
            pending[key] = cmd
            seen.add(key)
            continue
        require(pending.pop(key, None) == cmd, "unpaired_command")
        code = item.get("exit_code")
        output = item.get("aggregated_output")
        if type(code) is not int or not isinstance(output, str):
            raise ValueError
        require(item.get("status") == ("completed" if code == 0 else "failed"), "status_conflict")
        results.append((digest(cmd.encode()), code, digest(output.encode())))
    require(not pending, "unfinished_command")
    return results


def verify(path, pin, outer, cmd_sha, expected, output_sha):
    for value in (pin, cmd_sha, output_sha):
        if not re.fullmatch("[0-9a-f]{64}", value):
            raise ValueError
    if not all(re.fullmatch("-?[0-9]{1,10}", code) for code in (outer, expected)):
        raise ValueError
    if not path.is_file():
        raise ValueError
    with path.open("rb") as source:
        data = source.read(LIMIT + 1)
    if not data or len(data) > LIMIT:
        raise ValueError
    require(digest(data) == pin, "trace_changed")
    require(int(outer) == 0, "runner_failed")
    rows = commands(parse(data))
    selected = [row for row in rows if row[0] == cmd_sha]
    require(selected, "command_not_observed")
    require(len(selected) == 1, "repeated_command")
    _, code, output = selected[0]
    require(code == int(expected), "unexpected_exit")
    require(output == output_sha, "unexpected_output")
    return dict(command_exit=code, command_count=len(rows),
                nonzero_count=sum(r[1] != 0 for r in rows))


def main(args):
    if args in (["--help"], ["-h"]):
        print("command_trace.py FILE TRACE_SHA256 CODEX_EXIT COMMAND_SHA256 EXPECTED_EXIT OUTPUT_SHA256")
        print("Only checks the supplied record. Never executes a command or prints trace contents.")
        return 0
    try:
        if len(args) != 6:
            raise ValueError
        fields = verify(Path(args[0]), *args[1:])
        status = 0
    except Unverified as exc:
        status, fields = 1, {"reason": str(exc)}
    except (OSError, ValueError, RecursionError, OverflowError):
        status, fields = 2, {"reason": "invalid_input"}
    print(json.dumps(dict(trace_only=True, matched=status == 0, **fields)))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
