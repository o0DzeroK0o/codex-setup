"""Read one local snapshot against a sequence of independently pinned, ordered file plans."""
import argparse
import json
from pathlib import Path
import runpy
import sys


def histories(plans, single):
    require = single["require"]
    anchor = plans[0][0]
    paths = {}
    for number, (marker, files) in enumerate(plans, 1):
        require(marker == anchor, "different_anchor")
        for name, change in files.items():
            old, new = change["before"], change["after"]
            states = paths.setdefault(name, [(0, old)])
            require(states[-1][1] == old, "discontinuous")
            require(all(value != new for _, value in states), "repeated_state")
            states.append((number, new))
    endpoints = {k:dict(before=v[0][1], after=v[-1][1]) for k,v in paths.items()}
    single["validate"](dict(version=1, anchor=anchor, files=endpoints))
    return paths


def classify(paths, observed, count):
    matched, conflicts, pending = [], [], {}
    latest = 0
    for name, states in sorted(paths.items()):
        at = next((i for i, (_,value) in enumerate(states) if value == observed[name]), None)
        if at is None:
            conflicts.append(name)
            continue
        latest = max(latest, states[at][0])
        if at+1 == len(states):
            matched.append(name)
        else:
            pending[name] = states[at+1][0]
    if conflicts:
        return 1, dict(reason="content_conflict", conflicts=conflicts)
    first = min(pending.values(), default=count+1)
    if latest > first:
        return 1, dict(reason="order_conflict", earliest_pending=first, latest_seen=latest)
    return (3 if pending else 0), dict(
        matched=matched, pending=list(pending), completed_through=first-1,
        next_step=first if pending else None,
        remaining_here=[name for name,step in pending.items() if step == first])


def check(root, steps):
    single = runpy.run_path(str(Path(__file__).with_name("resume_check.py")))
    require = single["require"]
    require(2 <= len(steps) <= 16, "step_count")
    plans = []
    for pos,(path,pin) in enumerate(steps,1):
        item = single["load_plan"](Path(path),pin)
        if item is None:
            return 1, dict(reason="plan_changed", step=pos)
        plans.append(item)
    paths = histories(plans, single)
    single["plain"](root.lstat())
    require(root.is_dir(), "root")
    root = root.resolve(strict=True)
    anchor = plans[0][0]
    digest, used = single["inspect"](root, anchor["path"], single["MAX_TOTAL"])
    if digest != anchor["sha256"]:
        return 1, dict(reason="anchor_mismatch")
    observed = {}
    for name in sorted(paths):
        observed[name], size = single["inspect"](root, name, single["MAX_TOTAL"]-used)
        used += size
    return classify(paths, observed, len(plans))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--step", metavar=("PLAN","SHA256"), nargs=2, action="append", required=True)
    args = parser.parse_args()
    try:
        code, row = check(args.root, args.step)
    except (OSError, ValueError, RuntimeError, OverflowError, KeyError, SyntaxError) as exc:
        reason = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        code, row = 2, dict(error=reason)
    row.setdefault("next_step",None)
    print(json.dumps(dict(row, passed=code == 0, scope="chain_snapshot_only", executed=False)))
    return code


if __name__ == "__main__":
    sys.exit(main())
