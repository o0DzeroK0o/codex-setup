"""Changes in ownership and last writes can silently remove real coverage."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/python_review.py"
IMPORT = "import unittest\n"
A = "class Light(unittest.TestCase):\n    def test_ok(self): pass\n"
B = "class Critical(unittest.TestCase):\n    def test_total(self): self.assertEqual(2+2, 5)\n"
SETUP = "    def setUp(self): self.skipTest('not ready')\n"
MARK = "    __unittest_skip__ = True\n"


class Scope(unittest.TestCase):
    def compare(self, left, right, key=None, kind="selection"):
        with tempfile.TemporaryDirectory() as tmp:
            for name, source in (("a.py", left), ("b.py", right)):
                (Path(tmp)/name).write_text(IMPORT+source, encoding="utf8")
            p = subprocess.run([sys.executable, "-I", "-B", CLI, "compare", "a.py", "b.py"],
                               cwd=tmp, capture_output=True, timeout=12)
        self.assertEqual(p.returncode, int(key is not None), p.stdout)
        self.assertEqual(p.stderr, b"")
        result = json.loads(p.stdout)
        self.assertIs(result["runtime_verified"], False)
        self.assertEqual(result["before_tests"], result["after_tests"])
        if key is None:
            self.assertEqual(result["findings"], [])
        else:
            hits = [x for x in result["findings"] if x["kind"] == kind and x["test"] == key]
            self.assertEqual({x["side"] for x in hits}, {"old","new"})
            return hits

    def test_move_setup(self):
        hits = self.compare(A+SETUP+B, A+B+SETUP, "setUp")
        self.assertEqual({(x["line"],x["side"]) for x in hits}, {(4,"old"),(6,"new")})

    def test_move_class_marker(self):
        self.compare(A+MARK+B, A+B+MARK, "marker")

    def test_move_async_cleanup(self):
        cleanup = "    async def asyncTearDown(self): pass\n"
        self.compare(A+cleanup+B, A+B+cleanup, "asyncTearDown")

    def test_class_order_only(self):
        self.compare(A+SETUP+B+MARK, B+MARK+A+SETUP)

    def test_blank_line(self):
        self.compare(A+MARK+B, "\n"+A+"\n"+MARK+B)

    def test_last_write(self):
        one = "Critical.test_total = first\n"
        two = "Critical.test_total = second\n"
        self.compare(B+one+two, B+two+one, "Critical.test_total", "test_binding")

    def test_in_class_last_write(self):
        one = "    test_total = first\n"
        two = "    test_total = second\n"
        self.compare(B+one+two, B+two+one, "Critical.test_total", "test_binding")

    def test_repeated_marker(self):
        undo = "    __unittest_skip__ = False\n"
        self.compare(B+MARK+undo, B+undo+MARK, "marker")

    def test_independent_markers(self):
        one, two = "Light.__unittest_skip__ = True\n", "Critical.__unittest_skip__ = False\n"
        self.compare(A+B+one+two, A+B+two+one)

    def test_independent_writes(self):
        one, two = "Light.test_ok = left\n", "Critical.test_total = right\n"
        self.compare(A+B+one+two, A+B+two+one)

    def test_repeated_def(self):
        alt = "    def setUp(self): pass\n"
        self.compare(B+SETUP+alt, B+alt+SETUP, "setUp")

    def test_reword_whitespace(self):
        self.compare(B+SETUP, B+SETUP.replace("def setUp(self)", "def setUp( self )"))


if __name__ == "__main__":
    unittest.main()
