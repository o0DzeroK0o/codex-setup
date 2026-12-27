"""Behavior checks through the offline trace-coverage CLI."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/trace_coverage.py"
RETRY = ROOT / "assets/retry.json"


def event(action, phase, copies="one"):
    return dict(action=action, observed=dict(phase=phase, copies=copies))


WRITE = [event("write_ok", "done")]
REUSE = [event("lose_ack", "unknown"), event("read_back", "found"), event("reuse", "done")]


class Coverage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def check(self, code, *logs, spec=None, options=()):
        model = RETRY
        if spec is not None:
            model = self.root / "model.json"
            model.write_bytes(json.dumps(spec).encode())
        files = []
        for i, log in enumerate(logs):
            path = self.root / f"log{i}.json"
            path.write_bytes(log if isinstance(log, bytes) else json.dumps(log).encode())
            files.append(path)
        cmd = [sys.executable, "-I", "-B", CLI, model, *files, *options]
        p = subprocess.run(cmd, cwd=self.root, capture_output=True, timeout=12, stdin=subprocess.DEVNULL)
        self.assertEqual(p.returncode, code, (p.stdout, p.stderr))
        self.assertFalse(p.stderr)
        row = json.loads(p.stdout)
        self.assertIs(row["passed"], code == 0)
        self.assertIs(row["runtime_verified"], False)
        if code != 2:
            self.assertEqual(row["model_sha256"], hashlib.sha256(model.read_bytes()).hexdigest())
            self.assertEqual([r["sha256"] for r in row["logs"]],
                             [hashlib.sha256(p.read_bytes()).hexdigest() for p in files])
        return row

    def test_two_paths(self):
        row = self.check(0, WRITE, REUSE)
        self.assertEqual((row["covered"], row["transitions"], row["missing"]), (4, 4, 0))
        self.assertNotIn("next_actions", row)
        self.assertTrue(row["model_passed"])

    def test_terminal_is_not_full(self):
        row = self.check(3, WRITE)
        self.assertEqual(row["missing"], 3)
        self.assertEqual(row["next_actions"], ["lose_ack"])
        self.assertTrue(row["logs"][0]["terminal"])

    def test_shortest_missing_path(self):
        row = self.check(3, WRITE, REUSE[:2])
        self.assertEqual(row["next_actions"], ["lose_ack", "read_back", "reuse"])
        self.assertEqual(row["covered"], 3)

    def test_repeating_does_not_help(self):
        row = self.check(3, WRITE, WRITE, WRITE, WRITE)
        self.assertEqual(row["covered"], 1)

    def test_order_independent(self):
        self.assertEqual(self.check(0, REUSE, WRITE, REUSE)["covered"], 4)

    def test_partial_even_with_all_edges(self):
        row = self.check(3, WRITE, REUSE, REUSE[:1])
        self.assertEqual(row["missing"], 0)
        self.assertFalse(row["logs"][2]["terminal"])

    def test_mismatch_even_with_all_edges(self):
        row = self.check(1, WRITE, REUSE, REUSE[:1]+[event("read_back", "found", "two")])
        self.assertEqual(row["logs"][2]["mismatch_at"], 2)
        self.assertEqual(row["logs"][2]["fields"], ["copies"])
        self.assertTrue(row["model_passed"])

    def test_disabled_action(self):
        row = self.check(1, [event("reuse", "done")])
        self.assertEqual(row["covered"], 0)
        self.assertEqual(row["logs"][0]["reason"], "action_not_enabled")

    def test_new_state_same_action(self):
        spec = dict(initial=dict(x="a"),
                    actions={"wait":{"when":{}, "set":{"x":"a"}},
                             "go":{"when":{"x":"a"}, "set":{"x":"b"}}},
                    forbid={"bad":{"x":"z"}}, require={"ok":{"x":"b"}}, terminal=[])
        wait = dict(action="wait", observed=dict(x="a"))
        go = dict(action="go", observed=dict(x="b"))
        row = self.check(3, [wait, go], spec=spec)
        self.assertEqual((row["covered"], row["transitions"]), (2, 3))
        self.assertEqual(row["next_actions"], ["go", "wait"])
        self.assertEqual(self.check(0, [wait, go, wait], spec=spec)["covered"], 3)

    def test_extra_transition(self):
        spec = json.loads(RETRY.read_bytes())
        spec["actions"]["recover"] = spec["actions"]["read_back"]
        row = self.check(3, WRITE, REUSE, spec=spec)
        self.assertEqual(row["next_actions"], ["lose_ack", "recover"])

    def test_violation_has_priority(self):
        bad = json.loads((ROOT / "assets/blind-retry.json").read_bytes())
        row = self.check(1, WRITE, spec=bad)
        self.assertFalse(row["model_passed"])
        self.assertEqual(row["violations"]["duplicate"]["actions"], ["lose_ack", "blind_retry"])

    def test_unreachable_action(self):
        spec = json.loads(RETRY.read_bytes())
        spec["actions"]["never"] = {"when":{"phase":"never"},"set":{"phase":"done"}}
        row = self.check(1, WRITE, REUSE, spec=spec)
        self.assertEqual(row["unexercised"], ["never"])
        self.assertFalse(row["model_passed"])

    def test_incomplete_graph(self):
        row = self.check(3, WRITE, REUSE, options=("--limit", "2"))
        self.assertFalse(row["complete"])
        self.assertIsNone(row["missing"])
        self.assertNotIn("next_actions", row)

    def test_mismatch_on_incomplete_graph(self):
        row = self.check(1, [event("write_ok","done","zero")], options=("--limit", "1"))
        self.assertEqual(row["logs"][0]["mismatch_at"], 1)

    def test_bad_limit(self):
        self.assertEqual(self.check(2, WRITE, options=("--limit","0"))["error"], "limit")

    def test_empty_log(self):
        self.assertEqual(self.check(2, [])["error"], "trace_length")

    def test_invalid_shape_after_mismatch(self):
        self.assertEqual(self.check(2, [event("z", "bad"), {}])["error"], "trace_fields")

    def test_duplicate_key(self):
        self.assertEqual(self.check(2, b'[{"action":"a","action":"b"}]')["error"], "duplicate_key")

    def test_excess_logs(self):
        self.assertEqual(self.check(2, *([WRITE]*65))["error"], "log_count")
