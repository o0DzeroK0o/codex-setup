"""CLI checks for content reconciliation after an interrupted edit."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/resume_check.py"


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Resume(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root/"anchor.txt").write_bytes(b"v1")
        self.plan = {"version":1, "anchor":{"path":"anchor.txt", "sha256":digest(b"v1")},
                     "files":{"old.txt":{"before":digest(b"old"), "after":digest(b"planned")},
                              "new.txt":{"before":None, "after":digest(b"new")}}}
        self.old = self.root / "old.txt"
        self.old.write_bytes(b"old")
        self.new = self.root / "new.txt"

    def call(self, code, raw=None, pin=None):
        manifest = self.root/"plan.json"
        if raw is None:
            raw = json.dumps(self.plan, ensure_ascii=False).encode()
        manifest.write_bytes(raw)
        before = {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        result = subprocess.run([sys.executable, "-I", "-B", SCRIPT, manifest, "--root", self.root,
                                 "--pin", pin or digest(raw)], stdin=subprocess.DEVNULL,
                                cwd=self.root, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, code, (result.stdout, result.stderr))
        self.assertEqual(result.stderr, b"")
        self.assertNotIn(b"PRIVATE",result.stdout)
        row = json.loads(result.stdout)
        self.assertIs(row["passed"], code == 0)
        self.assertIs(row["executed"], False)
        self.assertEqual(before,{p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        return row

    def test_every_stop_and_repeat(self):
        start = self.call(3)
        self.assertEqual(start["pending"], ["new.txt","old.txt"])
        self.assertEqual(start,self.call(3))
        self.old.write_bytes(b"planned")
        partial = self.call(3)
        self.assertEqual(partial["matched"], ["old.txt"])
        self.assertEqual(partial["pending"], ["new.txt"])
        self.assertEqual(partial,self.call(3))
        self.new.write_bytes(b"new")
        final = self.call(0)
        self.assertEqual(final["matched"], ["new.txt","old.txt"])
        self.assertFalse(final["pending"] or final["conflicts"])
        self.assertEqual(final,self.call(0))

    def test_new_done_first(self):
        self.new.write_bytes(b"new")
        self.assertEqual(self.call(3)["pending"],["old.txt"])

    def test_local_edit_wins_over_pending(self):
        self.old.write_bytes(b"PRIVATE")
        row = self.call(1)
        self.assertEqual(row["conflicts"], ["old.txt"])
        self.assertEqual(row["pending"], ["new.txt"])

    def test_deleted_baseline(self):
        self.old.unlink()
        self.assertEqual(self.call(1)["conflicts"], ["old.txt"])

    def test_partial_write(self):
        self.new.write_bytes(b"n")
        self.assertEqual(self.call(1)["conflicts"], ["new.txt"])

    def test_both_conflict(self):
        self.new.write_bytes(b"PRIVATE")
        self.old.write_bytes(b"changed")
        self.assertEqual(self.call(1)["conflicts"], ["new.txt","old.txt"])

    def test_wrong_anchor(self):
        self.old.write_bytes(b"planned")
        self.new.write_bytes(b"new")
        (self.root/"anchor.txt").write_bytes(b"v2")
        self.assertEqual(self.call(1)["reason"],"anchor_mismatch")

    def test_missing_anchor(self):
        (self.root/"anchor.txt").unlink()
        self.assertEqual(self.call(1)["reason"],"anchor_mismatch")

    def test_pin_changed(self):
        self.assertEqual(self.call(1,pin=digest(b"other"))["reason"],"plan_changed")

    def test_translated_path(self):
        self.plan["files"]["tài liệu/nháp.md"] = self.plan["files"].pop("new.txt")
        self.assertIn("tài liệu/nháp.md",self.call(3)["pending"])

    def test_bad_paths(self):
        entry = self.plan["files"].pop("new.txt")
        for path in ("../x", "dir/./a", "C:/x", "x:alt", "/x", "u\\a", "con.txt", "A/b.", "x//b"):
            with self.subTest(path=path):
                self.plan["files"] = {path:entry}
                self.assertEqual(self.call(2)["error"],"path")

    def test_ambiguous_case(self):
        self.plan["files"]["OLD.txt"] = self.plan["files"]["new.txt"]
        self.assertEqual(self.call(2)["error"],"duplicate_path")

    def test_anchor_overlap(self):
        self.plan["files"]["anchor.txt"] = self.plan["files"]["new.txt"]
        self.assertEqual(self.call(2)["error"],"duplicate_path")

    def test_directory_instead(self):
        self.new.mkdir()
        self.assertEqual(self.call(2)["error"],"non_file")

    def test_duplicate_json(self):
        self.assertEqual(self.call(2,b'{"a":1,"a":2}')["error"],"duplicate_key")

    def test_reject_noop(self):
        self.plan["files"]["old.txt"]["after"] = digest(b"old")
        self.assertEqual(self.call(2)["error"],"no_change")

    def test_no_deletion(self):
        self.plan["files"]["old.txt"]["after"] = None
        self.assertEqual(self.call(2)["error"],"digest")

    def test_bad_version(self):
        self.plan["version"] = True
        self.assertEqual(self.call(2)["error"],"version")

    def test_unexpected_directive(self):
        self.plan["run"] = "ignored"
        self.assertEqual(self.call(2)["error"],"schema")

    def test_empty_plan(self):
        self.plan["files"].clear()
        self.assertEqual(self.call(2)["error"],"inventory")

    def test_limit(self):
        self.assertEqual(self.call(2,b" "*262145)["error"],"size")

    def test_file_also_directory(self):
        self.plan["files"]["d"] = self.plan["files"]["new.txt"]
        self.plan["files"]["d/note.txt"] = self.plan["files"]["new.txt"]
        self.assertEqual(self.call(2)["error"],"file_as_directory")

    def test_old_and_new_are_distinct_bytes(self):
        self.old.write_bytes(b"planned\n")
        self.assertEqual(self.call(1)["conflicts"],["old.txt"])

    def test_file_blocks_directory(self):
        self.plan["files"]["folder/out.txt"] = self.plan["files"].pop("new.txt")
        (self.root/"folder").write_bytes(b"data")
        self.assertEqual(self.call(2)["error"],"non_directory")

    def test_parent_is_missing(self):
        self.plan["files"]["folder/out.txt"] = self.plan["files"].pop("new.txt")
        self.assertEqual(self.call(3)["pending"],["folder/out.txt","old.txt"])

    def test_external_link_count(self):
        self.new.hardlink_to(self.old)
        self.assertEqual(self.call(2)["error"],"link")
