import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/python_review.py"


class Compilation(unittest.TestCase):
    def reject(self, src):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp)/"example.py").write_text(src, encoding="utf8")
            for argv in (["compare", "example.py", "example.py"], ["depth", "example.py"]):
                args = [sys.executable, "-I", "-B", str(CLI), *argv]
                run = subprocess.run(args, cwd=tmp, timeout=10, capture_output=True)
                self.assertEqual(run.returncode, 2, (argv, run.stdout[:200]))
                data = json.loads(run.stdout)
                self.assertEqual(data["error"], "SyntaxError")
                self.assertIs(data["runtime_verified"], False)

    def test_module_return(self):
        self.reject("return 42")

    def test_duplicate_parameter(self):
        self.reject("def f(x, x): pass")

    def test_invalid_loop_control(self):
        self.reject("continue")

    def test_unknown_future(self):
        self.reject("from __future__ import unknown_feature")
