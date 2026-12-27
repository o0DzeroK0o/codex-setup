"""Black-box tests for the two historical receipt formats."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/snapshot.py"


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Snapshot(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        (self.root/"a").write_bytes(b"one")
        self.pin = sha(b"one")

    def check(self, table, code, reason=None, path="receipt.json", pin=None):
        raw = table if isinstance(table, bytes) else json.dumps(table).encode()
        (self.root/"receipt.json").write_bytes(raw)
        cmd = [sys.executable, "-I", "-B", str(CLI), str(self.root), path, pin or sha(raw)]
        run = subprocess.run(cmd, capture_output=True, timeout=12)
        self.assertEqual(run.returncode, code, run.stdout)
        self.assertEqual(run.stderr, b"")
        result = json.loads(run.stdout)
        self.assertIs(result["passed"], code == 0)
        self.assertEqual(result["tests_run"], 0)
        self.assertIs(result["snapshot_only"], True)
        self.assertEqual(result.get("error"), reason)
        self.assertEqual((self.root/"a").read_bytes(), b"one")
        return result

    def test_flat(self):
        self.assertEqual(self.check({"sha256":{"a":self.pin.upper()}}, 0)["matched"], 1)

    def test_mixed(self):
        result = self.check({"targets":{"a":{"after":sha(b"two")},"lost":{"after":self.pin}}}, 1)
        self.assertEqual((result["matched"], result["changed"], result["missing"]), (0, ["a"], ["lost"]))

    def test_duplicate_valid(self):
        raw = ('{"sha256":{"a":"%s","a":"%s"}}' % (sha(b"two"), self.pin)).encode()
        self.check(raw, 2, "duplicate_key")

    def test_wrong_pin(self):
        self.check({"sha256":{"a":self.pin}}, 2, "pin_mismatch", pin="0"*64)

    def test_ambiguous(self):
        self.check({"targets":{}, "sha256":{"a":self.pin}}, 2, "schema")

    def test_before_only(self):
        self.check({"targets":{"a":{"before":self.pin}}}, 2, "digest")

    def test_collision(self):
        self.check({"sha256":{"a":self.pin,"A":self.pin}}, 2, "duplicate_path")

    def test_bad_paths(self):
        for path in ("../a","C:/a","/a","NUL.txt","x//a"):
            with self.subTest(path=path):
                self.check({"sha256":{path:self.pin}}, 2, "path")

    def test_escape_receipt(self):
        self.check({}, 2, "path", "../receipt.json")

    def test_empty(self):
        self.check({"sha256":{}}, 2, "inventory")

    def test_unreadable(self):
        self.check(b"\xff", 2, "UnicodeDecodeError")
