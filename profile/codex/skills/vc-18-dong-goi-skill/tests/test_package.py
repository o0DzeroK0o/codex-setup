import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / "scripts/check_package.py"
PEER = 'from pathlib import Path\nBASE = Path(__file__).resolve().parents[2] / "model/scripts/check.py"\n'


class Package(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.entry = self.put("demo/scripts/start.py", "print(42)\n")

    def put(self, rel, source):
        p = self.root / rel
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_text(source, encoding="utf-8")
        return p

    def check(self, code, *names):
        args = [sys.executable, "-I", "-B", str(TOOL), str(self.root), *(names or ("demo",))]
        p = subprocess.run(args, cwd=self.root, capture_output=True, timeout=8)
        self.assertEqual(p.stderr, b"")
        self.assertEqual(p.returncode, code, p.stdout[:500])
        report = json.loads(p.stdout)
        self.assertIs(report["runtime_verified"], False)
        self.assertIs(report["passed"], code == 0)
        return report

    def issue(self, reason):
        row = self.check(1)["findings"][0]
        self.assertEqual(row["kind"], reason)
        self.assertGreater(row["line"], 0)
        return row

    def test_unlisted_peer_even_if_available(self):
        self.entry.write_text(PEER)
        self.put("model/scripts/check.py", "raise Exception()")
        self.assertEqual(self.issue("undeclared_peer")["target"], "model/scripts/check.py")

    def test_included_peer_missing_file(self):
        self.entry.write_text(PEER)
        self.put("model/scripts/other.py", "pass")
        self.assertEqual(self.check(1, "demo", "model")["findings"][0]["kind"], "missing_peer")

    def test_declared_peer_and_repeat(self):
        self.entry.write_text(PEER)
        self.put("model/scripts/check.py", "raise Exception()")
        result = self.check(0, "model", "demo")
        self.assertEqual(result, self.check(0, "demo", "model"))
        self.assertEqual(len(result["files"]), 2)
        self.assertEqual(result["edges"][0]["target"], "model/scripts/check.py")

    def test_import_aliased(self):
        self.entry.write_text("import os, tests.fixture as value")
        self.assertEqual(self.issue("test_import")["target"], "tests.fixture")

    def test_relative(self):
        self.entry.write_text("from . import test_prices as rates")
        self.issue("test_import")

    def test_hidden_in_helper(self):
        self.entry.write_text("import helper")
        self.put("demo/scripts/helper.py", "def read():\n    from test_prices import due\n")
        self.assertEqual(self.issue("test_import")["file"], "demo/scripts/helper.py")

    def test_indirect_peer(self):
        self.entry.write_text(PEER)
        self.put("model/scripts/check.py", PEER.replace("model/", "other/"))
        issue = self.check(1, "demo", "model")["findings"][0]
        self.assertEqual((issue["kind"], issue["file"]), ("undeclared_peer", "model/scripts/check.py"))

    def test_literal_dynamic_import(self):
        self.entry.write_text("import importlib\nimportlib.import_module('foo.tests.data')")
        self.issue("test_import")

    def test_no_execution(self):
        self.entry.write_text("open('marker', 'w').close()\n")
        self.check(0)
        self.assertFalse((self.root / "marker").exists())

    def test_ignore_non_runtime(self):
        self.put("demo/scripts/test_example.py", "from test_prices import due")
        self.put("demo/scripts/tests/helper.py", "not valid Python")
        self.put("demo/tests/test_example.py", "not valid Python")
        self.entry.write_text("import unittest, contest, testing\ns='import tests.helper'\n# from test_x import x")
        self.assertEqual(list(self.check(0)["files"]), ["demo/scripts/start.py"])

    def test_non_module_name(self):
        self.entry.write_text("from unittest import TestCase\nfrom app import test_connection")
        self.check(0)

    def test_no_runtime(self):
        self.entry.rename(self.entry.with_name("test_x.py"))
        self.check(2)

    def test_bad_source(self):
        self.entry.write_text("if !:")
        self.check(2)

    def test_module_return(self):
        self.entry.write_text("return 42")
        self.check(2)

    def test_duplicate_arg(self):
        self.entry.write_text("def f(x, x): pass")
        self.check(2)

    def test_unknown_future(self):
        self.entry.write_text("from __future__ import unknown_feature")
        self.check(2)

    def test_continue(self):
        self.entry.write_text("continue")
        self.check(2)

    def test_path_as_name(self):
        self.check(2, "../demo")

    def test_repeated(self):
        self.check(2, "demo", "demo")

    def test_no_peer_for_a_doc_link(self):
        self.entry.write_text("link = 'model/scripts/check.py'\n")
        self.check(0)

    def test_peer_references_test_file(self):
        self.entry.write_text(PEER.replace("check.py", "test_check.py"))
        self.put("model/scripts/test_check.py", "pass")
        self.put("model/scripts/main.py", "pass")
        self.assertEqual(self.check(1, "demo", "model")["findings"][0]["kind"], "test_path")

    def test_invalid_peer_path(self):
        self.entry.write_text(PEER.replace("model/scripts", "../outside/scripts"))
        self.issue("unknown_path")

    def test_unsupported_dynamic_path(self):
        self.entry.write_text(PEER.replace('"model/scripts/check.py"', 'config'))
        self.issue("unknown_path")

    def test_relative_module(self):
        self.entry.write_text("from ..tests.data import INPUT")
        self.issue("test_import")
