"""Compare independent observation logs with reachable state/action pairs. Never run log content."""
import argparse
import json
from pathlib import Path
import runpy
import sys

MODEL = runpy.run_path(str(Path(__file__).resolve().with_name("statecheck.py")))
demand = MODEL["demand"]


def key(state):
    return tuple(sorted(state.items()))


def observe(spec, paths):
    seen, logs = set(), []
    state0 = spec["initial"]
    for path in paths:
        steps, digest = MODEL["read"](path)
        row = MODEL["compare_trace"](spec, steps)
        logs.append(dict(sha256=digest, **row))
        state = state0
        for entry in steps[:row["matched"]]:
            seen.add((key(state), entry["action"]))
            state = entry["observed"]
    return seen, logs


def first_gap(spec, seen):
    # A shortest path to any uncovered edge has only covered edges in its prefix.
    initial = spec["initial"]
    states, parents = [initial], [None]
    visited = {key(initial)}
    for index, state in enumerate(states):
        source = key(state)
        for name, rule in spec["actions"].items():
            if not MODEL["matches"](state, rule["when"]):
                continue
            if (source, name) not in seen:
                return MODEL["witness"](index, parents, states)["actions"] + [name]
            dest = state | rule["set"]
            target = key(dest)
            if target not in visited:
                visited.add(target)
                states.append(dest)
                parents.append((index, name))
    return None


def coverage(model, paths, limit):
    demand(1 <= len(paths) <= 64, "log_count")
    demand(1 <= limit <= 5000, "limit")
    spec, digest = MODEL["read"](model)
    MODEL["validate"](spec)
    report = MODEL["explore"](spec, limit, False)
    seen, logs = observe(spec, paths)
    complete = report["complete"]
    invalid = bool(report["violations"] or report["missing_targets"] or
                   report["unexercised"] or report["unreached_terminals"])
    mismatch = any("mismatch_at" in row for row in logs)
    unfinished = bool(spec["terminal"]) and any(not row.get("terminal") for row in logs)
    report.update(scope="model_trace_coverage", model_sha256=digest, logs=logs,
                  covered=len(seen), missing=None, model_passed=complete and not invalid)
    if complete:
        gap = first_gap(spec, seen)
        missing = report["transitions"] - len(seen)
        demand(missing >= 0 and (gap is None) == (missing == 0), "inconsistent_coverage")
        report["missing"] = missing
        if gap:
            report["next_actions"] = gap
    if invalid or mismatch:
        code = 1
    elif not complete or unfinished or report["missing"]:
        code = 3
    else:
        code = 0
    report["passed"] = code == 0
    return code, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("model", type=Path)
    parser.add_argument("logs", type=Path, nargs="+")
    parser.add_argument("--limit", type=int, default=1000)
    args = parser.parse_args()
    try:
        code, row = coverage(args.model, args.logs, args.limit)
    except (OSError, ValueError, RecursionError) as exc:
        reason = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        code, row = 2, dict(passed=False, complete=False, runtime_verified=False, error=reason)
    print(json.dumps(row, ensure_ascii=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
