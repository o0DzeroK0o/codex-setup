"""Black-box regression tests for the lauren-verify command."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


DRIVER = Path(__file__).resolve().parents[1] / "scripts" / "verify_cli.py"


class VerifyCliTests(unittest.TestCase):
    def invoke(self, *arguments):
        return subprocess.run(
            [sys.executable, "-B", str(DRIVER), *arguments],
            capture_output=True, text=True, timeout=10, check=False,
        )

    def child(self, options, code):
        result = self.invoke(*options, "--", sys.executable, "-B", "-c", code)
        return result.returncode, json.loads(result.stdout)

    def test_full_lines_in_each_stream_and_nonzero_expected_exit(self):
        status, report = self.child(
            ["--stdout-line", "ready", "--stdout-line", "first",
             "--stderr-line", "detail", "--exit-code", "7"],
            "import sys; print('first'); print('extra'); print('ready'); "
            "print('detail', file=sys.stderr); sys.exit(7)",
        )
        self.assertEqual(status, 0)
        self.assertTrue(report["passed"])
        self.assertEqual(report["actual_exit"], 7)
        self.assertTrue(all(check["found"] for check in report["checks"]))

    def test_rejects_substrings_case_folding_and_wrong_stream(self):
        status, report = self.child(
            ["--stdout-line", "ready", "--stdout-line", "ok", "--stderr-line", "other"],
            "print('already-ready'); print('OK'); print('other')",
        )
        self.assertEqual(status, 1)
        self.assertFalse(report["passed"])
        self.assertEqual([check["found"] for check in report["checks"]], [False]*3)

    def test_every_requested_line_must_match(self):
        status, report = self.child(
            ["--stdout-line", "found", "--stdout-line", "absent"], "print('found')"
        )
        self.assertEqual(status, 1)
        self.assertEqual([check["found"] for check in report["checks"]], [True, False])

    def test_matching_output_cannot_hide_exit_mismatch(self):
        status, report = self.child(["--stdout-line", "ready"], "import sys; print('ready'); sys.exit(4)")
        self.assertEqual(status, 1)
        self.assertEqual((report["expected_exit"], report["actual_exit"]), (0, 4))

    def test_requires_an_observation(self):
        result = self.invoke("--", sys.executable, "-c", "pass")
        self.assertEqual(result.returncode, 2)
        self.assertIn("at least one observable", result.stderr)

    def test_launch_error_is_distinct_from_failed_assertion(self):
        result = self.invoke("--stdout-line", "ready", "--", str(DRIVER.with_name("absent-test-child.exe")))
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.assertFalse(report["passed"])
        self.assertIn("error", report)


if __name__ == "__main__":
    unittest.main()
