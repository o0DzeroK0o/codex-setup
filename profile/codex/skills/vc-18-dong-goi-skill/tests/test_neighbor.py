"""Compare same-directory Python dependencies on disposable Skill layouts."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/check_package.py"
NEIGHBOR = 'Path(__file__).resolve().with_name("statecheck.py")'


class Neighbor(unittest.TestCase):
    def scan(self, code, expr, extra=(), prefix=""):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "demo/scripts"
            folder = base / prefix
            folder.mkdir(parents=True)
            source = "from pathlib import Path\nimport runpy\nvalue = " + expr
            (folder/"main.py").write_text(source, encoding="utf8")
            for target in extra:
                p = base / target
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("raise RuntimeError('must not run')", encoding="utf8")
            p = subprocess.run([sys.executable, "-I", "-B", CLI, tmp, "demo"], cwd=tmp,
                               stdin=subprocess.DEVNULL, capture_output=True, timeout=10)
            self.assertEqual(p.stderr, b"")
            self.assertEqual(p.returncode, code, p.stdout)
            row = json.loads(p.stdout)
            self.assertIs(row["passed"], code == 0)
            self.assertIs(row["runtime_verified"], False)
            return row

    def test_loader_missing(self):
        row = self.scan(1, "runpy.run_path(str(" + NEIGHBOR + "))")
        self.assertEqual(row["findings"], [dict(kind="missing_peer", file="demo/scripts/main.py",
                                               line=3, target="demo/scripts/statecheck.py")])

    def test_present_not_executed(self):
        row = self.scan(0, NEIGHBOR, ["statecheck.py"])
        self.assertEqual(row["edges"], [dict(file="demo/scripts/main.py",line=3,
                                             target="demo/scripts/statecheck.py")])

    def test_sibling_without_resolve(self):
        row = self.scan(1, 'Path(__file__).with_name("check_guides.py")')
        self.assertEqual(row["findings"][0]["target"], "demo/scripts/check_guides.py")

    def test_parent(self):
        row = self.scan(1, 'Path(__file__).resolve().parent / "helper.py"')
        self.assertEqual(row["findings"][0]["target"], "demo/scripts/helper.py")

    def test_nested(self):
        row = self.scan(0, NEIGHBOR, ["sub/statecheck.py"], "sub")
        self.assertEqual([e["target"] for e in row["edges"]], ["demo/scripts/sub/statecheck.py"])

    def test_wrong_level(self):
        row = self.scan(1, NEIGHBOR, ["statecheck.py"], "sub")
        self.assertEqual(row["findings"][0]["target"], "demo/scripts/sub/statecheck.py")

    def test_test_path(self):
        row = self.scan(1, 'Path(__file__).with_name("test_state.py")', ["test_state.py"])
        self.assertEqual(row["findings"][0]["kind"], "test_path")

    def test_bad_name(self):
        row = self.scan(1, 'Path(__file__).with_name("../other.py")')
        self.assertEqual(row["findings"][0]["kind"], "unknown_path")
        self.assertIsNone(row["findings"][0]["target"])

    def test_dynamic_name(self):
        row = self.scan(1, 'Path(__file__).with_name(name)')
        self.assertEqual(row["findings"][0]["kind"], "unknown_path")

    def test_keyword(self):
        row = self.scan(1, 'Path(__file__).with_name(name="other.py")')
        self.assertEqual(row["findings"][0]["target"], "demo/scripts/other.py")

    def test_non_script(self):
        self.assertFalse(self.scan(0, 'Path(__file__).with_name("doc.json")')["edges"])

    def test_unrelated_path(self):
        self.assertFalse(self.scan(0, 'Path(item).with_name("helper.py")')["edges"])

    def test_literal_in_text(self):
        self.assertFalse(self.scan(0, repr(NEIGHBOR))["edges"])

    def test_parent_subdir(self):
        row = self.scan(0, 'Path(__file__).parent / "util/service.py"', ["util/service.py"])
        self.assertEqual([e["target"] for e in row["edges"]], ["demo/scripts/util/service.py"])
