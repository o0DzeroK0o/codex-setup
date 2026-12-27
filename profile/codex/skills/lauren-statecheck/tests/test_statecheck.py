import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/statecheck.py"


def model(name="retry"):
    return json.loads((ROOT / "assets" / (name + ".json")).read_bytes())


class StateTests(unittest.TestCase):
    def check(self, spec, exit_code, *flags, trace=None):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "model.json"
            path.write_text(spec if isinstance(spec, str) else json.dumps(spec), encoding="utf-8")
            cmd = [sys.executable, "-I", "-B", str(CLI), str(path), *flags]
            if trace is not None:
                log = path.with_name("trace.json")
                log.write_text(json.dumps(trace), encoding="utf-8")
                cmd += ["--trace", str(log)]
            proc = subprocess.run(cmd, timeout=15, capture_output=True)
            self.assertEqual(proc.returncode, exit_code, proc.stderr[:300])
            out = json.loads(proc.stdout)
            self.assertIs(out["passed"], exit_code == 0)
            return out

    def test_safe_recovery(self):
        row = self.check(model(), 0, "--mermaid")
        self.assertEqual(row["states"], 4)
        self.assertEqual(row["transitions"], 4)
        self.assertTrue(row["complete"])
        self.assertEqual(row["scope"], "finite_model")
        self.assertIn("read_back", row["mermaid"])
        self.assertFalse(row["runtime_verified"])

    def test_shortest_counterexample(self):
        spec = model("blind-retry")
        spec["actions"]["detour"] = dict(when={"phase":"found"}, set={"copies":"two"})
        row = self.check(spec, 1)
        violation = row["violations"]["duplicate"]
        self.assertEqual(violation["actions"], ["lose_ack","blind_retry"])
        self.assertEqual(violation["state"]["copies"], "two")

    def test_initial_and_multiple_rules(self):
        spec = model("blind-retry")
        spec["forbid"]["already"] = {"phase":"pending"}
        out = self.check(spec, 1)
        self.assertEqual(out["violations"]["already"]["actions"], [])
        self.assertIn("duplicate", out["violations"])

    def test_deadlock_and_unreachable(self):
        spec = model()
        del spec["actions"]["read_back"]
        out = self.check(spec, 1)
        self.assertEqual(out["violations"]["$deadlock"]["actions"], ["lose_ack"])
        self.assertEqual(out["missing_targets"], ["verified"])
        self.assertIn("reuse", out["unexercised"])

    def test_guard_does_not_hide_transition(self):
        spec = model("blind-retry")
        spec["terminal"].append({"phase":"unknown"})
        out = self.check(spec, 1)
        self.assertIn("$terminal_enabled", out["violations"])
        self.assertIn("duplicate", out["violations"])

    def test_budget_is_not_a_pass(self):
        out = self.check(model("blind-retry"), 3, "--limit", "2")
        self.assertFalse(out["complete"])
        self.assertIsNone(out["missing_targets"])
        self.assertIsNone(out["unexercised"])
        self.check(model(), 0, "--limit", "4")
        spec = model("blind-retry")
        spec["forbid"]["blocked"] = {"phase":"pending"}
        self.assertFalse(self.check(spec, 1, "--limit","2")["complete"])

    def test_cycle_is_finite(self):
        spec = model()
        spec["actions"]["poll"] = dict(when={"phase":"unknown"}, set={"phase":"unknown"})
        out = self.check(spec, 0)
        self.assertEqual((out["states"],out["transitions"]), (4,5))

    def test_malformed(self):
        for item in ["{}", '{"a":1,"a":2}', dict(model(), forbid={}), dict(model(), require={}),
                     dict(model(), terminal=[{}]), dict(model(), wrong=True),
                     dict(model(), initial={"phase":True}), dict(model(), forbid={"x":{"typo":"a"}}),
                     dict(model(), actions={"oops":{"when":{},"set":{"copies":3}}})]:
            with self.subTest(item=item):
                self.check(item, 2)

    def test_trace(self):
        trace = [{"action":"lose_ack", "observed":{"phase":"unknown","copies":"one"}},
                 {"action":"read_back","observed":{"phase":"found","copies":"one"}},
                 {"action":"reuse","observed":{"phase":"done","copies":"one"}}]
        result = self.check(model(), 0, trace=trace)
        self.assertEqual(result["trace"]["matched"], 3)
        self.assertFalse(result["runtime_verified"])
        trace[1]["observed"]["copies"] = "two"
        self.assertEqual(self.check(model(), 1, trace=trace)["trace"]["mismatch_at"], 2)
        self.check(model(), 2, trace=[])
        self.check(model(), 1, trace=trace[1:])
        self.check(model(), 2, trace=[{"action":"lose_ack","observed":{"phase":"unknown"}}])


if __name__ == "__main__":
    unittest.main()
