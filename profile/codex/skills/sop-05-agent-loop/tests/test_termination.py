import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

FOLDER = Path(__file__).resolve().parents[1]
DRIVER = FOLDER / "scripts/termination.py"
BASE = FOLDER.parent / "lauren-statecheck/scripts/statecheck.py"
BOUNDED = FOLDER / "assets/bounded.json"
SPIN = FOLDER / "assets/spin.json"


def call(driver, *args):
    p = subprocess.run([sys.executable, "-I", "-B", str(driver), *map(str, args)],
                       capture_output=True, timeout=10)
    if p.stderr:
        raise AssertionError(p.stderr[:400])
    return p.returncode, json.loads(p.stdout)


def load(path):
    spec = importlib.util.spec_from_file_location("progress", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def longest_or_cycle(edges, path=(0,)):
    node = path[-1]
    if node in path[:-1]:
        return float("inf")
    return max((1 + longest_or_cycle(edges, path + (end,)) for _, end in edges[node]), default=0)


def walk(edges, start, actions):
    node = start
    for action in actions:
        node = dict(edges[node])[action]
    return node


class Termination(unittest.TestCase):
    def test_reachability_baseline(self):
        for path in (SPIN, BOUNDED):
            code, result = call(BASE, path)
            self.assertEqual(code, 0)
            self.assertTrue(result["passed"])
            self.assertFalse(result["runtime_verified"])

    def test_cycle_with_exit(self):
        code, result = call(DRIVER, SPIN, "--max-steps", 2)
        self.assertEqual(code, 1)
        self.assertFalse(result["passed"])
        self.assertEqual(result["reason"], "cycle")
        self.assertEqual(result["prefix"], ["pending_first"])
        self.assertEqual(result["cycle"], ["pending_last"])

    def test_exact_bound(self):
        code, result = call(DRIVER, BOUNDED, "--max-steps", 2)
        self.assertEqual(code, 0)
        self.assertTrue(result["passed"])
        self.assertEqual(result["worst_steps"], 2)
        self.assertFalse(result["runtime_verified"])
        self.assertNotIn("task_success", result)

    def test_longest_over_budget(self):
        code, result = call(DRIVER, BOUNDED, "--max-steps", 1)
        self.assertEqual(code, 1)
        self.assertEqual(result["reason"], "over_budget")
        self.assertEqual(len(result["longest"]), 2)
        self.assertEqual(result["longest"][0], "pending_first")

    def test_incomplete(self):
        code, result = call(DRIVER, SPIN, "--limit", 1, "--max-steps", 2)
        self.assertEqual(code, 3)
        self.assertFalse(result["complete"])
        self.assertFalse(result["passed"])

    def test_safety_first(self):
        data = json.loads(BOUNDED.read_bytes())
        del data["actions"]["ready_first"]["set"]["ready"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps(data))
            code, row = call(DRIVER, path, "--max-steps", 3)
        self.assertEqual(code, 1)
        self.assertIn("false_success", row["safety"]["violations"])
        self.assertFalse(row["passed"])

    def test_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text('{"x":1,"x":2}')
            for src, limit, budget in [(path, 10, 2), (BOUNDED, 257, 2), (BOUNDED, 3, -1)]:
                code, result = call(DRIVER, src, "--limit", limit, "--max-steps", budget)
                self.assertEqual(code, 2)
                self.assertFalse(result["passed"])

    def test_all_three_vertex_graphs(self):
        candidate = load(DRIVER)
        for mask in range(512):
            graph = [[(str(j), j) for j in range(3) if mask & (1 << (3*i+j))] for i in range(3)]
            want = longest_or_cycle(graph)
            got = candidate.paths(graph)
            if want == float("inf"):
                start = walk(graph, 0, got["prefix"])
                self.assertTrue(got["cycle"], mask)
                self.assertEqual(walk(graph, start, got["cycle"]), start, mask)
                self.assertLessEqual(len(got["cycle"]) + len(got["prefix"]), 3)
            else:
                self.assertEqual(got["worst_steps"], want, mask)
                self.assertEqual(len(got["longest"]), want)
                self.assertFalse(graph[walk(graph, 0, got["longest"])])

    def test_parallel_actions(self):
        self.assertEqual(load(DRIVER).paths([[("a", 1), ("b", 1)], []])["worst_steps"], 1)

    def test_late_delivery_cannot_turn_exhaustion_into_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipt"
            safe = poll_fixture(path, 3, False)
            self.assertFalse(path.exists())
            self.assertEqual([x["observed"]["phase"] for x in safe], ["last", "exhausted"])
            unsafe = poll_fixture(path, 3, True)
            self.assertEqual(len(unsafe), 3)
            self.assertEqual(unsafe[-1]["observed"]["phase"], "done")

    def test_missing_checker(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "isolated" / "scripts" / DRIVER.name
            path.parent.mkdir(parents=True)
            path.write_bytes(DRIVER.read_bytes())
            code, row = call(path, SPIN, "--max-steps", 2)
        self.assertEqual(code, 2)
        self.assertEqual(row["error"], "FileNotFoundError")
        self.assertFalse(row["passed"])

    def test_shortest_loop(self):
        graph = [[("a", 1), ("b", 3)], [("next", 2)], [("back", 1)], [("spin", 3)]]
        got = load(DRIVER).paths(graph)
        self.assertEqual(got["prefix"], ["b"])
        self.assertEqual(got["cycle"], ["spin"])

    def test_file_poll_replay(self):
        checker = load(BASE)
        for path, broken in [(SPIN, True), (BOUNDED, False)]:
            model = json.loads(path.read_bytes())
            for ready_at in (1, 2, None):
                with tempfile.TemporaryDirectory() as tmp:
                    log = poll_fixture(Path(tmp) / "receipt", ready_at, broken)
                trace = checker.compare_trace(model, log)
                stuck = broken and ready_at is None
                self.assertEqual(trace, {"matched": len(log), "terminal": not stuck})
                self.assertEqual(len(log), ready_at or (3 if stuck else 2))
                final = log[-1]["observed"]["phase"]
                self.assertEqual(final, "done" if ready_at else "last" if broken else "exhausted")


def poll_fixture(path, ready_at, broken):
    log = []
    phase = "first"
    for tick in range(1, 4):
        if tick == ready_at:
            path.write_bytes(b"OK")
        ready = path.exists() and path.read_bytes() == b"OK"
        action = ("ready_" if ready else "pending_") + phase
        phase = "done" if ready else "last" if broken or phase == "first" else "exhausted"
        log.append(dict(action=action, observed=dict(phase=phase, ready="yes" if ready else "no")))
        if phase != "last":
            break
    return log
