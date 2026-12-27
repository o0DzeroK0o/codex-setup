"""Validate one fixed three-arm, three-replicate ledger. Never launch or rank agents."""
from collections import defaultdict
import json
import re
import sys


def ablation(plan, rows):
    if len(rows) > 100:
        raise ValueError("too many rows")
    tag = r"[_-]*[a-z0-9][a-z0-9_-]*"
    if len(plan) > 128 or not re.fullmatch(tag, plan):
        raise ValueError("invalid plan")
    trial = re.compile(rf"([ABC][123]):({tag}):({tag}):(clean|leak|unknown):(pass|fail|unknown):(10|[0-9]|-)")
    slots = {f"{g}{i}" for g in "ABC" for i in (1,2,3)}
    seen, sessions, issues, failed = set(), {}, set(), []
    scores = defaultdict(list)
    for row in rows:
        match = trial.fullmatch(row)
        if not match or max(map(len, match.group(2, 3))) > 128:
            raise ValueError("invalid trial")
        key, session, setup, audit, status, score = match.groups()
        if key in seen:
            issues.add("duplicate:" + key)
        if session in sessions:
            issues.add("reused_session:" + sessions[session])
            issues.add("reused_session:" + key)
        if setup != plan:
            issues.add("setup:" + key)
        if audit != "clean" or status == "unknown":
            issues.add("unverified:" + key)
        if status == "pass" and score == "-":
            issues.add("missing_score:" + key)
        if status == "fail":
            failed.append(key)
        if score != "-":
            scores[key[0]].append(int(score))
        sessions[session] = key
        seen.add(key)
    issues.update("missing:" + key for key in slots-seen)
    report = dict(ledger_only=True, received=len(rows), issues=sorted(issues), failed=sorted(failed))
    if not issues:
        report["median"] = {g:sorted(scores[g])[1] for g in "ABC" if not any(k[0]==g for k in failed)}
    return report


def main(args):
    if args in (["-h"], ["--help"]):
        print("ablation.py PLAN SLOT:SESSION:PLAN:AUDIT:REQUIRED:SCORE ...")
        return 0
    try:
        if not args:
            raise ValueError("missing plan")
        result = ablation(args[0], args[1:])
    except ValueError as exc:
        print(json.dumps(dict(error=str(exc), ledger_only=True)))
        return 2
    print(json.dumps(result))
    return int(bool(result["issues"] or result["failed"]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
