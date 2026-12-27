"""Regression checks for false receipts through the actual capture command."""
import unittest
import test_evidence as harness


class Signals(unittest.TestCase):
    def setUp(self):
        self.case = harness.EvidenceTests()
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)

    def reports(self, positive=None, negative=None):
        extra = f"**({negative or {}} if value==0 else {positive or {}}),"
        self.case.write("check.py", harness.DRIVER.replace("dict(passed=", "dict(" + extra + "passed="))

    def reject(self, positive=None, negative=None):
        self.reports(positive, negative)
        row = self.case.capture(1)
        self.assertEqual(row["reason"], "driver_mismatch")
        self.assertFalse((self.case.root / "run.json").exists())

    def test_missing_exits(self):
        self.reject(dict(checks=[dict(found=True)]))

    def test_boolean_exit(self):
        self.reject(dict(checks=[dict(found=True)], expected_exit=False, actual_exit=0))

    def test_counts_disagree(self):
        self.reject(self.exact(2))

    def test_wrong_control(self):
        self.reject(negative=dict(checks=[dict(found=True)], expected_exit=0, actual_exit=0))

    def test_metadata_only(self):
        self.reports(negative=dict(expected_failures=0))
        self.case.write("zero.json", dict(exit=1, fields=dict(expected_failures=0)))
        self.case.capture(2)
        self.assertFalse((self.case.root / "ran.txt").exists())
        self.assertFalse((self.case.root / "run.json").exists())

    def test_blocked_negative(self):
        self.reject(negative=dict(blocked=1))

    def test_cannot_use_audit_as_execution(self):
        self.reject(dict(scope="snapshot_only", executed=False))

    def test_nested_unexecuted(self):
        self.reject(dict(runs=[dict(status="passed", executed=False)]))

    def test_malformed_count(self):
        self.reject(self.exact(True))

    def test_missing_stream(self):
        report = self.exact(1)
        report["checks"].pop()
        self.reject(report)

    def test_nested_blocked_negative(self):
        self.reject(negative=dict(runs=[dict(status="failed", blocked=1)]))

    def test_real_negative_exit_or_mismatch(self):
        wrong_line = self.exact(1)
        wrong_line["checks"][0]["found"] = False
        self.reports(self.exact(1), wrong_line)
        self.case.audit(self.case.capture()["pin"])

    def test_actual_exit_is_failure(self):
        self.reports(self.exact(1), dict(self.exact(1), actual_exit=1))
        self.case.audit(self.case.capture()["pin"])

    def test_observable_zero(self):
        self.reports(dict(executed=True), dict(executed=True))
        self.case.audit(self.case.capture()["pin"])

    def test_missing_line(self):
        self.reject(dict(checks=[dict(found=True)], expected_exit=0, actual_exit=0))

    def test_blank_only(self):
        self.reject(dict(checks=[dict(stream="stdout", line=" ", found=True)], expected_exit=0, actual_exit=0))

    def test_absent_checks(self):
        self.reject(dict(expected_exit=0, actual_exit=1))

    def test_line_mode(self):
        row = dict(checks=[dict(stream="stdout", line="ready", found=True)], expected_exit=0, actual_exit=0)
        self.reports(row)
        self.case.audit(self.case.capture()["pin"])

    def test_false_even_with_equal_exits(self):
        self.reject(negative=dict(checks=[dict(stream="stderr", line="ready", found=True)],
                                  expected_exit=0, actual_exit=0))

    @staticmethod
    def exact(actual):
        return dict(expected_exit=0, actual_exit=0, checks=[
            dict(stream="stdout", mode="exact", expected_count=1, actual_count=actual, found=True),
            dict(stream="stderr", mode="exact", expected_count=0, actual_count=0, found=True),
        ])
