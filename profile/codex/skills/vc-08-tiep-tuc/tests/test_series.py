"""Exercise the CLI on isolated receipts. No test command is read from a receipt."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/snapshot.py"


def digest(data):
    return hashlib.sha256(data).hexdigest()


OLD, NEW, THIRD = map(digest, (b"old", b"new", b"third"))


def step(file="a", before=OLD, after=NEW):
    return {"targets": {file: {"before": before, "after": after}}}


class Series(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.root = Path(box.name)
        (self.root / "a").write_bytes(b"new")
        self.base = {"sha256": {"a": OLD.upper()}}

    def run_case(self, *docs, code=0, reason=None, wrong_pin=False):
        args = [sys.executable, "-I", "-B", str(SCRIPT), str(self.root)]
        pins = []
        for index, doc in enumerate(docs):
            path = self.root / f"part{index}.json"
            raw = json.dumps(doc).encode()
            path.write_bytes(raw)
            pins.append(digest(raw))
            args.extend(["--then"] if index else [])
            args.extend((path.name, pins[-1]))
        if wrong_pin:
            args[-1] = "0" * 64
        def snapshot():
            return {f.name: f.read_bytes() for f in self.root.iterdir()}
        before = snapshot()
        p = subprocess.run(args, capture_output=True, timeout=12)
        self.assertEqual(before, snapshot())
        self.assertEqual(p.returncode, code, p.stdout)
        self.assertFalse(p.stderr, p.stderr)
        report = json.loads(p.stdout)
        self.assertIs(report["snapshot_only"], True)
        self.assertIs(report["passed"], code == 0)
        self.assertEqual(report["tests_run"], 0)
        self.assertEqual(report.get("error"), reason)
        if code != 2:
            self.assertEqual(report["manifest_sha256s"], pins)
            self.assertNotIn("manifest_sha256", report)
        return report

    def test_overlay(self):
        result = self.run_case(self.base, step())
        self.assertEqual((result["checked"], result["matched"]), (1, 1))

    def test_one_gap(self):
        (self.root / "b").write_bytes(b"third")
        result = self.run_case(step(before=None, after=OLD), step("b", None, THIRD), step())
        self.assertEqual(result["matched"], 2)

    def test_first_only(self):
        self.base["sha256"]["lost"] = OLD
        result = self.run_case(self.base, step(), step("b", None), code=1)
        self.assertEqual((result["checked"], result["missing"]), (3, ["b", "lost"]))

    def test_old_content(self):
        (self.root / "a").write_bytes(b"old")
        result = self.run_case(self.base, step(), code=1)
        self.assertEqual((result["matched"], result["changed"]), (0, ["a"]))

    def test_discontinuity(self):
        self.run_case(self.base, step(before=THIRD), code=2, reason="discontinuous")

    def test_false_create(self):
        self.run_case(self.base, step(before=None), code=2, reason="discontinuous")

    def test_missing_before(self):
        self.run_case(self.base, {"targets": {"b": {"after": NEW}}}, code=2, reason="before")

    def test_malformed_before(self):
        self.run_case(self.base, step("b", False), code=2, reason="digest")

    def test_late_flat(self):
        self.run_case(self.base, {"sha256": {"a": NEW}}, code=2, reason="before")

    def test_case_alias(self):
        self.run_case(self.base, step("A"), code=2, reason="duplicate_path")

    def test_wrong_late_pin(self):
        self.run_case(self.base, step(), code=2, reason="pin_mismatch", wrong_pin=True)

    def test_bad_middle_pin_content(self):
        self.run_case(self.base, step(after="x"), step(before=THIRD), code=2, reason="digest")

    def test_too_many(self):
        self.run_case(self.base, *[step(f"b{i}", None) for i in range(16)], code=2, reason="step_count")

    def test_cross_receipt_file_as_directory(self):
        self.run_case(self.base, step("a/b", None), code=2, reason="file_as_directory")

    def test_union_limit(self):
        large = {"sha256": {f"b{i}": OLD for i in range(1024)}}
        self.run_case(large, step("a", None), code=2, reason="inventory")

    def test_reused_receipt(self):
        self.run_case(self.base, step("b", None), step("b", None), code=2, reason="repeated_manifest")

    def test_reversion_only_final_bytes(self):
        self.run_case({"sha256": {"a": NEW}}, step(before=NEW, after=OLD), step())
