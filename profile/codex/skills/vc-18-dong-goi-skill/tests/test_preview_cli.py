"""Exercise the opt-in preview through the Windows CLI on a local toy project."""
import json
from pathlib import Path
import os
import runpy
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1]/"scripts"
P = runpy.run_path(str(TOOLS/"probe_loading.py"))
NAME = "demo-school"


class PreviewCli(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.path, source = P["prepare"](self.root, 1)
        self.path.write_text(source+"PRIVATE_EXAMPLE\n",encoding="utf8")

    def call(self, expected, *options):
        proc = subprocess.run([sys.executable, "-I", "-B", TOOLS/"check_registry.py",
                               "--project", self.root/"project", *options, NAME],
                              cwd=self.root/"config", env=P["environment"](self.root,os.environ),
                              stdin=subprocess.DEVNULL, timeout=105, capture_output=True)
        self.assertEqual(proc.returncode, expected, proc.stderr)
        self.assertEqual(proc.stderr, b"")
        self.assertNotIn(b"PRIVATE_EXAMPLE", proc.stdout)
        self.assertNotIn(b"<skills_instructions>", proc.stdout)
        result = json.loads(proc.stdout)
        self.assertIs(result["passed"], expected==0)
        self.assertIs(result["execution_verified"],False)
        self.assertIs(result["implicit_selection_verified"],False)
        self.assertIs(result["attachment_verified"],False)
        return result

    def test_present(self):
        row = self.call(0,"--preview")
        self.assertEqual(row["matched"],[NAME])
        self.assertEqual(row["preview"]["matched"],[NAME])
        self.assertEqual(row["preview"]["issues"],[])

    def test_opt_in_only(self):
        policy = self.path.parent/"agents/openai.yaml"
        policy.parent.mkdir()
        policy.write_text("policy:\n  allow_implicit_invocation: false\n",encoding="utf8")
        self.assertNotIn("preview",self.call(0))
        row = self.call(1,"--preview")
        self.assertEqual(row["matched"],[NAME])
        self.assertEqual(row["preview"]["matched"],[])
        self.assertEqual(row["preview"]["issues"],[dict(name=NAME,reason="missing")])

    def test_wrong_registry_skips_preview(self):
        self.path.unlink()
        row = self.call(1,"--preview")
        self.assertEqual(row["issues"],[dict(name=NAME,reason="missing_file")])
        self.assertIsNone(row["preview"])
