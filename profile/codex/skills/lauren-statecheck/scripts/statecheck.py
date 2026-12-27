"""Exhaust finite constant-assignment models. Compare optional observations without running commands."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def demand(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    data = dict(pairs)
    demand(len(data) == len(pairs), "duplicate_key")
    return data


def read(path):
    with path.open("rb") as f:
        raw = f.read(262145)
    demand(len(raw) <= 262144, "input_too_large")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique), hashlib.sha256(raw).hexdigest()


def identifier(value):
    return type(value) is str and re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_-]{0,47}", value)


def mapping(obj, maximum):
    demand(type(obj) is dict and 1 <= len(obj) <= maximum and all(map(identifier, obj)), "invalid_map")


def pattern(obj, keys, empty=False):
    demand(type(obj) is dict and obj.keys() <= keys and (empty or obj)
           and all(map(identifier, obj.values())), "invalid_pattern")


def validate(spec):
    fields = {"initial", "actions", "require", "forbid", "terminal"}
    demand(type(spec) is dict and set(spec) == fields, "model_fields")
    mapping(spec["initial"], 16)
    keys = spec["initial"].keys()
    pattern(spec["initial"], keys)
    mapping(spec["actions"], 64)
    for rule in spec["actions"].values():
        demand(type(rule) is dict and set(rule) == {"when","set"}, "action_fields")
        pattern(rule["when"], keys, empty=True)
        pattern(rule["set"], keys)
    for group in ("forbid","require"):
        mapping(spec[group], 24)
        for cond in spec[group].values():
            pattern(cond, keys)
    demand(type(spec["terminal"]) is list and len(spec["terminal"]) <= 16, "terminal_list")
    for cond in spec["terminal"]:
        pattern(cond, keys)


def matches(state, cond):
    return all(state[key] == value for key, value in cond.items())


def compare_trace(spec, trace):
    demand(type(trace) is list and 1 <= len(trace) <= 1024, "trace_length")
    for entry in trace:
        demand(type(entry) is dict and set(entry) == {"action","observed"}
               and identifier(entry["action"]), "trace_fields")
        observed = entry["observed"]
        demand(type(observed) is dict and observed.keys() == spec["initial"].keys(), "trace_shape")
        pattern(observed, spec["initial"].keys())
    state = spec["initial"]
    for i, entry in enumerate(trace, 1):
        step = spec["actions"].get(entry["action"])
        if not step or not matches(state, step["when"]):
            return dict(matched=i-1, mismatch_at=i, reason="action_not_enabled")
        state = state | step["set"]
        fields = sorted(k for k in state if state[k] != entry["observed"][k])
        if fields:
            return dict(matched=i-1, mismatch_at=i, reason="state_mismatch", fields=fields)
    return dict(matched=len(trace), terminal=any(matches(state, t) for t in spec["terminal"]))


def witness(index, parents, states):
    path = []
    current = index
    while current:
        current, action = parents[current]
        path.append(action)
    return dict(actions=path[::-1], state=states[index])


def chart(states, edges, failed):
    lines = ["flowchart LR"]
    for i, state in enumerate(states):
        label = ", ".join(f"{k}={v}" for k,v in state.items())
        lines.append(f'  s{i}["{label}"]')
        if i in failed:
            lines.append(f"  style s{i} fill:#ffb4a6,color:#211")
    for start, action, end in edges:
        lines.append(f"  s{start} -->|{action}| s{end}")
    return "\n".join(lines)


def explore(spec, limit, draw):
    initial = spec["initial"]
    states = [initial]
    parents = [None]
    # Updates only replace existing keys, so every state shares the initial order.
    ids = {tuple(initial.values()): 0}
    failures, covered, used, failed_nodes = {}, set(), set(), set()
    reached = set()
    edges = []
    count = 0
    complete = True
    index = 0
    while index < len(states):
        state = states[index]
        covered.update(k for k, cond in spec["require"].items() if matches(state, cond))
        violations = [k for k, cond in spec["forbid"].items() if matches(state, cond)]
        enabled = [(k, a) for k, a in spec["actions"].items() if matches(state, a["when"])]
        terminals = [i for i, cond in enumerate(spec["terminal"]) if matches(state, cond)]
        reached.update(terminals)
        terminal = bool(terminals)
        if terminal and enabled:
            violations.append("$terminal_enabled")
        if not terminal and not enabled:
            violations.append("$deadlock")
        for rule in violations:
            failed_nodes.add(index)
            if rule not in failures:
                failures[rule] = witness(index, parents, states)
        for name, action in enabled:
            result = state | action["set"]
            key = tuple(result.values())
            used.add(name)
            count += 1
            if key not in ids:
                if len(states) >= limit:
                    complete = False
                    continue
                ids[key] = len(states)
                states.append(result)
                parents.append((index, name))
            if draw and count <= 64:
                edges.append((index, name, ids[key]))
        index += 1
    report = dict(scope="finite_model", runtime_verified=False, complete=complete, limit=limit,
                  states=len(states), transitions=count, violations=failures,
                  unreached_terminals=sorted(set(range(len(spec["terminal"])))-reached) if complete else None,
                  missing_targets=sorted(spec["require"].keys()-covered) if complete else None,
                  unexercised=sorted(spec["actions"].keys()-used) if complete else None)
    if draw:
        if complete and len(states) <= 32 and count <= 64:
            report["mermaid"] = chart(states, edges, failed_nodes)
        else:
            report["chart_omitted"] = "over_chart_limit" if complete else "incomplete"
    return report


def check(path, limit, draw=False, trace_path=None):
    demand(type(limit) is int and 1 <= limit <= 5000, "limit")
    spec, digest = read(path)
    validate(spec)
    result = explore(spec, limit, draw)
    result["model_sha256"] = digest
    if trace_path:
        trace, result["trace_sha256"] = read(trace_path)
        result["trace"] = compare_trace(spec, trace)
    if result["violations"] or "mismatch_at" in result.get("trace", {}):
        code = 1
    elif not result["complete"]:
        code = 3
    elif result["missing_targets"] or result["unexercised"] or result["unreached_terminals"]:
        code = 1
    elif trace_path and not result["trace"]["terminal"]:
        code = 3
    else:
        code = 0
    result["passed"] = code == 0
    return code, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--limit", type=int, default=1000)
    parser.add_argument("--mermaid", action="store_true")
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    try:
        code, result = check(args.model, args.limit, args.mermaid, args.trace)
    except (OSError, ValueError, RecursionError) as exc:
        reason = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        code, result = 2, dict(passed=False, complete=False, error=reason, runtime_verified=False)
    print(json.dumps(result, ensure_ascii=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
