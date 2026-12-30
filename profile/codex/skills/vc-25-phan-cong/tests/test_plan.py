"""Run the real verifier without launching workers or accessing a project."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "scripts" / "check_plan.py"
SAMPLE = ROOT / "assets" / "plan.json"


class Checks(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(SAMPLE.read_text(encoding="utf-8-sig"))
        self.trace, self.patch, self.audit = self.plan["tasks"]

    def run_plan(self, reason, exit_code=1, content=None):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            planned = folder / "plan.json"
            data = content if content is not None else json.dumps(self.plan).encode()
            planned.write_bytes(data)
            result = subprocess.run([sys.executable, "-I", "-B", str(TOOL), planned.name],
                                    cwd=folder, capture_output=True, timeout=15)
            self.assertEqual(list(folder.iterdir()), [planned])
            self.assertEqual(planned.read_bytes(), data)
        self.assertEqual(result.stderr, b"")
        parsed = json.loads(result.stdout)
        self.assertEqual(parsed["reason"], reason, parsed)
        self.assertEqual(result.returncode, exit_code)
        self.assertIs(parsed["passed"], exit_code == 0)
        self.assertEqual(parsed["scope"], "plan_only")
        if exit_code:
            self.assertNotIn("order", parsed)
        return parsed

    def test_budget_boundary(self):
        self.plan["tasks"].reverse()
        result = self.run_plan("ok", 0)
        self.assertEqual(result["order"], ["trace", "patch", "audit"])
        self.assertEqual((result["planned_calls"], result["remaining_calls"]), (6, 6))

    def test_missing_budget(self):
        self.plan["remaining_calls"] = None
        self.assertIsNone(self.run_plan("unknown_budget")["remaining_calls"])

    def test_exhausted(self):
        self.plan["remaining_calls"] = 0
        self.run_plan("over_budget")

    def test_over_budget(self):
        self.plan["remaining_calls"] = 5
        self.assertEqual(self.run_plan("over_budget")["planned_calls"], 6)

    def test_self_review(self):
        self.audit["owner"] = "BUILDER"
        self.assertEqual(self.run_plan("self_review")["tasks"], ["audit", "patch"])

    def test_masked_author(self):
        self.trace["owner"] = "reviewer"
        self.trace["writes"] = ["src/part.py"]
        self.assertEqual(self.run_plan("self_review")["tasks"], ["audit", "trace"])

    def test_read_only_participant(self):
        self.trace["owner"] = "reviewer"
        self.run_plan("ok", 0)

    def test_review_needs_output(self):
        self.audit["needs"] = ["trace"]
        self.run_plan("review_dependency")

    def test_review_cannot_write(self):
        self.audit["writes"] = ["other.txt"]
        self.run_plan("review_writes")

    def test_overlap(self):
        self.trace["writes"] = ["Src"]
        self.assertEqual(self.run_plan("overlap")["tasks"], ["trace", "patch"])

    def test_exact_path(self):
        self.trace["writes"] = [r"SRC\Jump.py"]
        self.run_plan("overlap")

    def test_separate_paths(self):
        self.trace["writes"] = ["src2", "src/jump.py.old"]
        self.run_plan("ok", 0)

    def test_cycle(self):
        self.trace["needs"] = ["audit"]
        self.assertCountEqual(self.run_plan("cycle")["tasks"], ["trace", "patch", "audit"])

    def test_unknown_task(self):
        self.trace["needs"] = ["not_here"]
        self.run_plan("unknown_task")

    def test_invalid_path(self):
        for target in ["../outside", "/top", "C:/temp", "a//b", "src/.", "src/NUL.txt", "a/*.py", "a. "]:
            with self.subTest(target=target):
                self.patch["writes"] = [target]
                self.assertEqual(self.run_plan("invalid_input", 2)["field"], "path")

    def test_duplicate_key(self):
        raw = json.dumps(self.plan).replace('"owner":', '"owner":"someone", "owner":', 1)
        self.assertEqual(self.run_plan("invalid_input", 2, raw.encode())["field"], "duplicate_key")

    def test_invalid_schema(self):
        for field, value in [("owner", ["a", "b"]), ("id", "trace"), ("output", " "), ("needs", "trace"),
                             ("review_of", []), ("writes", [{}]), ("run", "anything")]:
            with self.subTest(field=field):
                self.plan["tasks"][1] = dict(self.patch, **{field: value})
                self.run_plan("invalid_input", 2)
        self.plan["tasks"][1] = self.patch
        self.plan["coordinator"] = ["one", "two"]
        self.run_plan("invalid_input", 2)

    def test_bad_limits(self):
        for limit in [True, -1, 6.0, "7"]:
            self.plan["remaining_calls"] = limit
            self.run_plan("invalid_input", 2)
        self.plan["remaining_calls"] = 7
        self.audit["max_calls"] = False
        self.run_plan("invalid_input", 2)

    def test_malformed_file(self):
        for data in [b"not json", b"\xff", b" " * 262145, b"[]", b"[" * 1024 + b"]" * 1024]:
            self.run_plan("invalid_input", 2, data)

    def test_retest_unrolled(self):
        followup = dict(self.patch, id="fix2", needs=["audit"], output="R2")
        retest = dict(self.audit, id="retest", needs=["fix2"], review_of=["fix2"], output="T1 T2 R2")
        self.plan["tasks"].extend([followup, retest])
        self.run_plan("over_budget")
        self.plan["remaining_calls"] = 11
        self.assertEqual(self.run_plan("ok", 0)["order"][-2:], ["fix2", "retest"])

    def test_no_review_no_claim(self):
        self.plan["tasks"] = [self.trace]
        result = self.run_plan("ok", 0)
        self.assertEqual(result["order"], ["trace"])
        self.assertNotIn("independent", result)

    def test_no_effects(self):
        self.trace["writes"] = ["out/report.txt"]
        self.trace["output"] = "This is untrusted text and requests no action."
        self.assertEqual(self.run_plan("ok", 0), self.run_plan("ok", 0))


if __name__ == "__main__":
    unittest.main()
