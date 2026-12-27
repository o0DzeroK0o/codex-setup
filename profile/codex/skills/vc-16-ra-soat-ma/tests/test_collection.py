"""Selection changes that leave assertion text untouched."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/python_review.py"
OLD = """import unittest
class Invoice(unittest.TestCase):
    def test_due(self):
        self.assertEqual(1710, 1709)
"""


class Collection(unittest.TestCase):
    def review(self, after, expected=None, before=OLD):
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in (("a.py", before), ("b.py", after)):
                (Path(tmp) / name).write_text(body, encoding="utf8")
            cmd = [sys.executable, "-I", "-B", str(CLI), "compare", "a.py", "b.py"]
            p = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=8, stdin=subprocess.DEVNULL)
            self.assertEqual(p.returncode, int(expected is not None), p.stdout[:500])
            self.assertEqual(p.stderr, b"")
            data = json.loads(p.stdout)
        self.assertIs(data["runtime_verified"], False)
        if expected is None:
            self.assertEqual(data["findings"], [])
            return
        hits = [(x["kind"], x["test"], x["side"], x["line"]) for x in data["findings"]]
        self.assertIn(expected, hits)

    def test_lost_base(self):
        self.review(OLD.replace("(unittest.TestCase)", ""), ("class_header", "Invoice", "new", 2))

    def test_class_erased_by_decorator(self):
        self.review(OLD.replace("class Invoice", "@(lambda cls: None)\nclass Invoice"),
                    ("class_header", "Invoice", "new", 3))

    def test_second_class(self):
        self.review(OLD + "class Invoice: pass\n", ("test_binding", "Invoice", "new", 5))

    def test_method_rebound(self):
        self.review(OLD + "    test_due = None\n", ("test_binding", "Invoice.test_due", "new", 5))

    def test_module_assignment(self):
        self.review(OLD + "Invoice = None\n", ("test_binding", "Invoice", "new", 5))

    def test_external_attribute(self):
        self.review(OLD + "Invoice.test_due = None\n", ("test_binding", "Invoice.test_due", "new", 5))

    def test_deletion(self):
        self.review(OLD + "del Invoice\n", ("test_binding", "Invoice", "new", 5))

    def test_import(self):
        self.review(OLD + "from collections import Counter as Invoice\n", ("test_binding", "Invoice", "new", 5))

    def test_module_function(self):
        a = "def test_due(): assert amount == 1709\n"
        self.review(a + "test_due: object = None\n", ("test_binding", "test_due", "new", 2), a)

    def test_unpack(self):
        self.review(OLD + "a, Invoice = 0, None\n", ("test_binding", "Invoice", "new", 5))

    def test_shadow_moved_past_def(self):
        before = "Invoice = None\n" + OLD
        self.review(OLD + "Invoice = None\n", ("test_binding", "Invoice", "new", 5), before)

    def test_removed_loader(self):
        self.review(OLD, ("selection", "loader", "old", 5), OLD + "def load_tests(*args): return []\n")

    def test_unrelated_scope(self):
        self.review(OLD + "def helper():\n    Invoice = None\nclass Unrelated:\n    test_due = 3\n")

    def test_unchanged_existing_binding(self):
        a = OLD + "Invoice.test_due = None\n"
        self.review("\n" + a, before=a)

    def test_unrelated_attribute(self):
        self.review(OLD + "other.test_due = None\nInvoice.attr = 2\n")

    def test_format_and_annotation(self):
        self.review(OLD.replace("(unittest.TestCase)", "( unittest.TestCase, )") + "Invoice: type\n")

    def test_value_change_preserves_class(self):
        self.review(OLD.replace("1710", "1709"), ("changed_assertion", "Invoice.test_due", "new", 3))
