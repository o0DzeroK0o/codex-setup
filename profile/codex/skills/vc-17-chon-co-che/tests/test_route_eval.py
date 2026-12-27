"""Black-box checks for the offline evaluator. No service calls."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RouteTests(unittest.TestCase):
    def call(self, data=None, threshold=None, status=0):
        with tempfile.TemporaryDirectory(prefix="case with spaces ") as tmp:
            fixture = ROOT / "assets/phan-luong.json"
            if data is not None:
                fixture = Path(tmp) / "cases.json"
                fixture.write_text(json.dumps(data), encoding="utf-8-sig")
            original = fixture.read_bytes()
            cmd = [sys.executable, "-B", str(ROOT / "scripts/route_eval.py"), str(fixture)]
            if threshold is not None:
                cmd += ["--threshold", str(threshold)]
            r = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=10)
            self.assertEqual(r.returncode, status, r.stdout + r.stderr)
            self.assertEqual(original, fixture.read_bytes())
            self.assertEqual(len(list(Path(tmp).iterdir())), int(data is not None))
            return json.loads(r.stdout if not status else r.stderr)

    def test_no_default_decision(self):
        r = self.call()
        self.assertEqual((r["routed"], r["review"], r["error_among_routed"]), (0, 6, None))

    def test_known_wrong_and_deferred(self):
        r = self.call(threshold=.9)
        self.assertEqual((r["total"], r["routed"], r["wrong"], r["review"]), (6, 3, 1, 3))
        self.assertEqual(r["reasons"], {"invalid_prediction": 2, "below_threshold": 1})
        self.assertEqual(r["error_among_routed"], 1/3)
        self.assertEqual(r["by_truth"]["bug"]["missed"], 1)
        self.assertEqual(r["by_truth"]["idea"]["false_positive"], 1)
        self.assertEqual(r, self.call(threshold=.9))

    def test_boundaries_and_repeated_rows(self):
        data = {"labels": ["x"], "cases": [dict(truth="x", label="x", score=v)
                                          for v in [0, 1, 1, .99]]}
        self.assertEqual(self.call(data, 1)["routed"], 2)
        self.assertEqual(self.call(data, 0)["routed"], 4)

    def test_unknowns_and_bad_scores_require_review(self):
        rows = [dict(truth="x", label="x", score=v) for v in [True, -1, "0.9", 2, None]]
        rows.extend([dict(truth="x", label="y", score=1), dict(truth="x")])
        r = self.call({"labels": ["x"], "cases": rows}, 0)
        self.assertEqual(r["reasons"], {"invalid_prediction": len(rows)})

    def test_malformed_inputs(self):
        for x in ["nan", "inf", 1.01, -.01]:
            self.assertIn("error", self.call(threshold=x, status=2))
        for labels, cases in [([], [{}]), (["x"], []), (["x", "x"], [dict(truth="x")]),
                              (["x"], [dict(truth="y")]), ([" x"], [{}])]:
            self.assertIn("error", self.call(dict(labels=labels, cases=cases), status=2))
