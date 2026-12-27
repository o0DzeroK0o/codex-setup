"""Check all maximal paths of a finite lauren-statecheck model against a step bound."""
import argparse
from collections import deque
import importlib.util
import json
from pathlib import Path
import sys


BASE = Path(__file__).resolve().parents[2] / "lauren-statecheck/scripts/statecheck.py"


def load_checker():
    spec = importlib.util.spec_from_file_location("statecheck", BASE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def graph_of(checker, model, total):
    keys = tuple(model["initial"])
    states = [model["initial"]]
    ids = {tuple(states[0][k] for k in keys): 0}
    edges = []
    for state in states:
        row = []
        for label, rule in model["actions"].items():
            if not checker.matches(state, rule["when"]):
                continue
            end = state | rule["set"]
            key = tuple(end[k] for k in keys)
            if key not in ids:
                checker.demand(len(ids) < total, "model_drift")
                ids[key] = len(states)
                states.append(end)
            row.append((label, ids[key]))
        edges.append(row)
    checker.demand(len(edges) == total, "state_count")
    return edges


def bfs(graph, start, close=False):
    todo = deque([start])
    routes = {start: []}
    while todo:
        node = todo.popleft()
        for action, target in graph[node]:
            if close and target == start:
                return routes[node] + [action]
            if target not in routes:
                routes[target] = routes[node] + [action]
                todo.append(target)
    return None if close else routes


def longest_path(graph, reachable):
    incoming = dict.fromkeys(reachable, 0)
    for node in reachable:
        for _, target in graph[node]:
            incoming[target] += 1
    ready = deque(node for node in incoming if not incoming[node])
    best = {0: []}
    visited = 0
    while ready:
        node = ready.popleft()
        visited += 1
        for action, target in graph[node]:
            if len(best[node]) + 1 > len(best.get(target, [])):
                best[target] = best[node] + [action]
            incoming[target] -= 1
            if not incoming[target]:
                ready.append(target)
    if visited != len(incoming):
        raise ValueError("cycle_not_reported")
    return max(best.values(), key=len)


def paths(graph):
    routes = bfs(graph, 0)
    shortest = None
    for node, prefix in routes.items():
        cycle = bfs(graph, node, close=True)
        if cycle and (shortest is None or len(prefix) + len(cycle) < shortest[0]):
            shortest = len(prefix) + len(cycle), prefix, cycle
    if shortest:
        return dict(prefix=shortest[1], cycle=shortest[2])
    longest = longest_path(graph, routes)
    return dict(worst_steps=len(longest), longest=longest)


def check(path, limit, budget):
    checker = load_checker()
    checker.demand(type(limit) is int and 1 <= limit <= 256, "limit")
    checker.demand(type(budget) is int and 0 <= budget <= 1000000, "budget")
    model, digest = checker.read(path)
    checker.validate(model)
    safety = checker.explore(model, limit, False)
    report = dict(model_sha256=digest, max_steps=budget, safety=safety, complete=safety["complete"])
    if safety["violations"]:
        return 1, dict(report, reason="safety")
    if not safety["complete"]:
        return 3, dict(report, reason="state_limit")
    if any(safety[k] for k in ("missing_targets", "unexercised", "unreached_terminals")):
        return 1, dict(report, reason="coverage")
    graph = graph_of(checker, model, safety["states"])
    checker.demand(sum(map(len, graph)) == safety["transitions"], "transition_count")
    report.update(paths(graph))
    if "cycle" in report:
        return 1, dict(report, reason="cycle")
    if report["worst_steps"] > budget:
        return 1, dict(report, reason="over_budget")
    return 0, dict(report, reason="bounded")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("model", type=Path)
    parser.add_argument("--max-steps", type=int, required=True)
    parser.add_argument("--limit", type=int, default=256)
    args = parser.parse_args()
    try:
        code, report = check(args.model, args.limit, args.max_steps)
    except (OSError, ImportError, ValueError, RecursionError) as exc:
        message = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        code, report = 2, dict(error=message, complete=False)
    report.update(scope="bounded_termination", passed=code == 0, runtime_verified=False)
    print(json.dumps(report))
    return code


if __name__ == "__main__":
    sys.exit(main())
