"""Check a local VC25 JSON plan. Never open declared outputs or start workers."""
import argparse
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re
import sys
import unicodedata

MAX_BYTES = 256 * 1024
FIELDS = {"id", "owner", "needs", "writes", "output", "max_calls"}
DEVICE = re.compile(r"(?:con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])(?:\..*)?", re.I)


def require(condition, code):
    if not condition:
        raise ValueError(code)


def unique_object(pairs):
    row = dict(pairs)
    require(len(pairs) == len(row), "duplicate_key")
    return row


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", value)


def count(value):
    return type(value) is int and 0 <= value <= 10**9


def ids(value):
    return (isinstance(value, list) and len(value) <= 128
            and all(map(token, value)) and len(value) == len(set(value)))


def write_scope(value):
    require(isinstance(value, str) and 0 < len(value) <= 512, "path")
    parts = unicodedata.normalize("NFC", value).replace("\\", "/").casefold().split("/")
    for part in parts:
        require(part and not part.endswith((".", " ")) and not DEVICE.fullmatch(part), "path")
        require(part.isprintable() and not re.search(r'[:<>"|?*]', part), "path")
    return tuple(parts)


def validate(plan):
    keys = {"coordinator", "tasks", "remaining_calls"}
    require(isinstance(plan, dict) and set(plan) == keys and token(plan["coordinator"]), "coordinator_or_keys")
    require(plan["remaining_calls"] is None or count(plan["remaining_calls"]), "remaining_calls")
    rows = plan["tasks"]
    require(isinstance(rows, list) and 1 <= len(rows) <= 128, "tasks")
    tasks = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) in (FIELDS, FIELDS | {"review_of"}), "task_keys")
        name = row["id"]
        require(token(name) and name == name.lower() and name not in tasks, "task_id")
        require(token(row["owner"]) and count(row["max_calls"]), "owner_or_calls")
        require(isinstance(row["output"], str) and row["output"].strip()
                and row["output"].isprintable(), "output")
        require(ids(row["needs"]), "needs")
        if "review_of" in row:
            require(ids(row["review_of"]) and row["review_of"], "review_of")
        require(isinstance(row["writes"], list) and len(row["writes"]) <= 16, "writes")
        tasks[name] = dict(row, owner=row["owner"].lower(), writes=[write_scope(p) for p in row["writes"]])
    return tasks


def verdict(reason, **details):
    return dict(passed=reason == "ok", scope="plan_only", reason=reason, **details)


def upstream_writes(tasks, target):
    pending = list(tasks[target]["needs"])
    seen = set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        pending.extend(tasks[name]["needs"])
        if tasks[name]["writes"]:
            yield name


def review_issue(tasks, name):
    task = tasks[name]
    if "review_of" not in task:
        return None
    if task["writes"]:
        return verdict("review_writes", tasks=[name])
    for target in task["review_of"]:
        if target not in task["needs"]:
            return verdict("review_dependency", tasks=[name, target])
        for author in (target, *upstream_writes(tasks, target)):
            if task["owner"] == tasks[author]["owner"]:
                return verdict("self_review", tasks=[name, author])
    return None


def overlap(tasks):
    claims = []
    for name, row in tasks.items():
        for path in row["writes"]:
            for previous, other in claims:
                size = min(len(path), len(other))
                if path[:size] == other[:size] and row["owner"] != tasks[previous]["owner"]:
                    return [previous, name]
            claims.append((name, path))
    return []


def check(plan):
    tasks = validate(plan)
    for name, row in tasks.items():
        for source in row["needs"]:
            if source not in tasks:
                return verdict("unknown_task", tasks=[name, source])
    try:
        order = list(TopologicalSorter({k: t["needs"] for k, t in tasks.items()}).static_order())
    except CycleError as exc:
        return verdict("cycle", tasks=[name for name in tasks if name in exc.args[1]])
    for name in order:
        issue = review_issue(tasks, name)
        if issue:
            return issue
    pair = overlap(tasks)
    if pair:
        return verdict("overlap", tasks=pair)
    planned = sum(row["max_calls"] for row in tasks.values())
    remaining = plan["remaining_calls"]
    totals = dict(planned_calls=planned, remaining_calls=remaining)
    if remaining is None:
        return verdict("unknown_budget", **totals)
    if planned > remaining:
        return verdict("over_budget", **totals)
    return verdict("ok", order=order, **totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="Path to a trusted local file, up to 256 KiB")
    args = parser.parse_args()
    try:
        require(args.plan.is_file(), "not_file")
        with args.plan.open("rb") as handle:
            data = handle.read(MAX_BYTES + 1)
        require(len(data) <= MAX_BYTES, "size")
        plan = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object)
        result = check(plan)
    except (OSError, ValueError, RecursionError) as exc:
        code = str(exc) if type(exc) is ValueError and re.fullmatch(r"[a-z_]+", str(exc)) else "file_or_json"
        print(json.dumps(verdict("invalid_input", field=code)))
        return 2
    print(json.dumps(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
