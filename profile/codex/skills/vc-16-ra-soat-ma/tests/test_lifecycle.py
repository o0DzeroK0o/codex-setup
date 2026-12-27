"""Check selection changes through the shipped CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/python_review.py"
BASE = "import unittest\nclass Checks(unittest.TestCase):\n    def test_due(self): pass\n"


class Lifecycle(unittest.TestCase):
    def compare(self, added, hit, before=BASE):
        with tempfile.TemporaryDirectory() as work:
            a, b = Path(work)/'a.py', Path(work)/'b.py'
            a.write_text(before)
            b.write_text(before + added)
            run = subprocess.run([sys.executable, "-I", "-B", str(CLI), "compare", str(a), str(b)],
                                 capture_output=True, timeout=15)
        self.assertEqual(run.returncode, int(hit is not None), run.stdout)
        findings = json.loads(run.stdout)["findings"]
        if hit:
            self.assertIn(("selection", hit, 4), [(f["kind"], f["test"], f["line"]) for f in findings])
        else:
            self.assertEqual(findings, [])

    def test_cleanup(self):
        self.compare("    def tearDown(self): raise ValueError\n", "tearDown")

    def test_prepare(self):
        self.compare("    def setUp(self): self.limit = 100\n", "setUp")

    def test_expected_failure(self):
        self.compare("Checks.test_due.__unittest_expecting_failure__ = True\n", "marker")

    def test_async_cleanup(self):
        self.compare("    async def asyncTearDown(self): pass\n", "asyncTearDown")

    def test_read_marker(self):
        self.compare("x = Checks.test_due.__unittest_skip__\n", None)

    def test_unrelated(self):
        self.compare("    def setup_data(self): pass\n", None)
