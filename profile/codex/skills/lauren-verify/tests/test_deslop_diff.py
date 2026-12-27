import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts" / "deslop_diff.py"


class DeslopDiffTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(CLI), *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_clean_diff_passes(self):
        diff = self.root / "clean.diff"
        diff.write_text(
            "--- a/app.py\n"
            "+++ b/app.py\n"
            "@@ -1,0 +1,2 @@\n"
            "+def add(a, b):\n"
            "+    return a + b\n",
            encoding="utf-8",
        )
        r = self.run_cli("--diff-file", str(diff), "--cwd", str(self.root))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        data = json.loads(r.stdout)
        self.assertTrue(data["passed"])
        self.assertEqual(data["findings"], [])
        self.assertEqual(data["counts"], {})

    def test_flags_comment_swallowed_any_and_deep_nesting(self):
        diff = self.root / "bad.diff"
        diff.write_text(
            "--- a/mod.py\n"
            "+++ b/mod.py\n"
            "@@ -1,0 +1,4 @@\n"
            "+# returns A\n"
            "+except:\n"
            "+                return 1\n"
            "+x = 2\n"
            "--- a/view.ts\n"
            "+++ b/view.ts\n"
            "@@ -1,0 +1,2 @@\n"
            "+const v = data as any;\n"
            "+// stale comment\n",
            encoding="utf-8",
        )
        r = self.run_cli("--diff-file", str(diff), "--cwd", str(self.root))
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        data = json.loads(r.stdout)
        self.assertFalse(data["passed"])
        kinds = {item["kind"] for item in data["findings"]}
        self.assertEqual(kinds, {"added_comment", "swallowed_exception", "any_cast", "deep_nesting"})
        self.assertEqual(data["counts"]["added_comment"], 2)
        self.assertEqual(data["counts"]["swallowed_exception"], 1)
        self.assertEqual(data["counts"]["any_cast"], 1)
        self.assertEqual(data["counts"]["deep_nesting"], 1)

    def test_ignores_directives_shebangs_and_urls(self):
        diff = self.root / "directives.diff"
        diff.write_text(
            "--- a/tool.py\n"
            "+++ b/tool.py\n"
            "@@ -1,0 +1,3 @@\n"
            "+#!/usr/bin/env python3\n"
            "+import os  # noqa: F401\n"
            "+# type: ignore[assignment]\n"
            "--- a/app.ts\n"
            "+++ b/app.ts\n"
            "@@ -1,0 +1,3 @@\n"
            "+// @ts-expect-error legacy\n"
            "+// eslint-disable-next-line no-console\n"
            "+const url = 'https://example.com/path';\n",
            encoding="utf-8",
        )
        r = self.run_cli("--diff-file", str(diff), "--cwd", str(self.root))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        data = json.loads(r.stdout)
        self.assertTrue(data["passed"])
        self.assertEqual(data["findings"], [])

    def test_flags_large_file(self):
        big = self.root / "big.py"
        big.write_text("\n".join(f"x_{i} = {i}" for i in range(12)) + "\n", encoding="utf-8")
        r = self.run_cli("--files", "big.py", "--max-lines", "10", "--cwd", str(self.root))
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        data = json.loads(r.stdout)
        self.assertFalse(data["passed"])
        self.assertEqual(data["counts"], {"large_file": 1})
        self.assertEqual(data["findings"][0]["file"], "big.py")

    def test_invalid_inputs_exit_2(self):
        r_missing = self.run_cli("--diff-file", "does-not-exist.diff")
        self.assertEqual(r_missing.returncode, 2)
        self.assertIn("error:", r_missing.stderr)

        r_bad_arg = self.run_cli("--files", "a.py", "--max-nesting", "0")
        self.assertEqual(r_bad_arg.returncode, 2)
        self.assertIn("error:", r_bad_arg.stderr)


if __name__ == "__main__":
    unittest.main()
