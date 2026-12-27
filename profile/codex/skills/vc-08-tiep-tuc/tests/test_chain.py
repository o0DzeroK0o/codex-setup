"""CLI cases for the ordered, read-only resume check."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/chain_check.py"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def change(old, new):
    return dict(before=sha(old) if old is not None else None, after=sha(new))


class Chain(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.anchor = dict(path="anchor.txt",sha256=sha(b"base"))
        self.write("anchor.txt", b"base")
        self.write("a",b"old")
        self.first = {"a":change(b"old",b"mid"),"b":change(None,b"b")}
        self.second = {"a":change(b"mid",b"final"),"c":change(None,b"c")}

    def write(self, name, data):
        (self.root/name).write_bytes(data)

    def advance(self):
        self.write("a",b"mid")
        self.write("b",b"b")

    def snapshot(self):
        return {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def call(self, code, steps=None, bad_pin=None, other=None):
        args = []
        for index, files in enumerate(steps if steps is not None else [self.first,self.second],1):
            anchor = other if index==2 and other is not None else self.anchor
            data = json.dumps(dict(version=1,anchor=anchor,files=files)).encode()
            name = f"step-{index}.json"
            self.write(name,data)
            args.extend(["--step",name,sha(b"x") if bad_pin==index else sha(data)])
        before = self.snapshot()
        cmd = [sys.executable,"-I","-B",SCRIPT,"--root",self.root,*args]
        p = subprocess.run(cmd,cwd=self.root,capture_output=True,timeout=12,stdin=subprocess.DEVNULL)
        self.assertEqual(p.returncode,code,(p.stdout,p.stderr))
        self.assertEqual(p.stderr,b"")
        self.assertNotIn(b"PRIVATE",p.stdout)
        self.assertEqual(self.snapshot(),before)
        row = json.loads(p.stdout)
        self.assertIs(row["executed"],False)
        self.assertIs(row["passed"],code==0)
        self.assertEqual(row["scope"],"chain_snapshot_only")
        return row

    def test_baseline(self):
        row = self.call(3)
        self.assertEqual(row["pending"],["a","b","c"])
        self.assertEqual(row["completed_through"],0)
        self.assertEqual(row["next_step"],1)

    def test_first_partial(self):
        self.write("a",b"mid")
        row = self.call(3)
        self.assertEqual(row["next_step"],1)
        self.assertEqual(row["pending"],["a","b","c"])
        self.assertEqual(row["remaining_here"],["b"])

    def test_first_reverse_order(self):
        self.write("b",b"b")
        row = self.call(3)
        self.assertEqual(row["matched"],["b"])
        self.assertEqual(row["remaining_here"],["a"])

    def test_middle(self):
        self.advance()
        row = self.call(3)
        self.assertEqual(row["pending"],["a","c"])
        self.assertEqual(row["completed_through"],1)
        self.assertEqual(row["next_step"],2)
        self.assertEqual(row,self.call(3))

    def test_second_partial(self):
        self.advance()
        self.write("c",b"c")
        self.assertEqual(self.call(3)["remaining_here"],["a"])

    def test_final(self):
        self.advance()
        self.write("a",b"final")
        self.write("c",b"c")
        row = self.call(0)
        self.assertEqual(row["matched"],["a","b","c"])
        self.assertEqual(row["pending"],[])
        self.assertEqual(row["remaining_here"],[])
        self.assertIsNone(row["next_step"])
        self.assertEqual(row["completed_through"],2)
        self.assertEqual(row,self.call(0))

    def test_applied_second_before_first(self):
        self.write("b",b"b")
        self.write("c",b"c")
        row = self.call(1)
        self.assertEqual(row["reason"],"order_conflict")
        self.assertIsNone(row["next_step"])

    def test_advance_twice_before_peer(self):
        self.write("a",b"final")
        self.assertEqual(self.call(1)["reason"],"order_conflict")

    def test_unknown_content(self):
        self.write("a",b"PRIVATE")
        row = self.call(1)
        self.assertEqual(row["conflicts"],["a"])
        self.assertIsNone(row["next_step"])

    def test_missing_original(self):
        (self.root/"a").unlink()
        self.assertEqual(self.call(1)["conflicts"],["a"])

    def test_incompatible_history(self):
        self.second["a"] = change(b"old",b"final")
        self.assertEqual(self.call(2)["error"],"discontinuous")

    def test_reintroduction(self):
        self.second["b"] = change(None,b"new")
        self.assertEqual(self.call(2)["error"],"discontinuous")

    def test_repeat_bytes(self):
        self.second["a"] = change(b"mid",b"old")
        self.assertEqual(self.call(2)["error"],"repeated_state")

    def test_anchor_drift(self):
        self.write("anchor.txt",b"other")
        self.assertEqual(self.call(1)["reason"],"anchor_mismatch")

    def test_different_plans_anchor(self):
        other = dict(self.anchor,path="other.txt")
        self.assertEqual(self.call(2,other=other)["error"],"different_anchor")

    def test_casing_alias_between_steps(self):
        self.second["B"] = change(None,b"other")
        self.assertEqual(self.call(2)["error"],"duplicate_path")

    def test_file_as_parent_between_steps(self):
        self.second["b/c"] = change(None,b"nested")
        self.assertEqual(self.call(2)["error"],"file_as_directory")

    def test_plan_pin_position(self):
        for i in (1,2):
            with self.subTest(i=i):
                row = self.call(1,bad_pin=i)
                self.assertEqual(row["reason"],"plan_changed")
                self.assertEqual(row["step"],i)
                self.assertIsNone(row["next_step"])

    def test_step_count(self):
        for n in (1,17):
            with self.subTest(n=n):
                self.assertEqual(self.call(2,[self.first]*n)["error"],"step_count")

    def test_merged_limit(self):
        self.first.update({f"f{i}":change(None,b"x") for i in range(126)})
        self.assertEqual(self.call(2)["error"],"inventory")

    def test_gap(self):
        self.advance()
        gap = {"d":change(None,b"d")}
        steps = [self.first,gap,self.second]
        self.assertEqual(self.call(3,steps)["remaining_here"],["d"])
        self.write("d",b"d")
        self.assertEqual(self.call(3,steps)["next_step"],3)

    def test_created_then_revised(self):
        self.second["b"] = change(b"b",b"last")
        self.assertEqual(self.call(3)["next_step"],1)
        self.advance()
        self.assertEqual(self.call(3)["remaining_here"],["a","b","c"])

    def test_wrong_order_plans(self):
        self.assertEqual(self.call(2,[self.second,self.first])["error"],"discontinuous")

    def test_one_invalid_step(self):
        self.second["bad"] = change(b"x",b"x")
        self.assertEqual(self.call(2)["error"],"no_change")

    def broken_package(self, old):
        tool = self.root/"chain_check.py"
        tool.write_bytes(SCRIPT.read_bytes())
        if old:
            (self.root/"resume_check.py").write_text("def require(ok, reason): pass\n",encoding="utf8")
        cmd = [sys.executable,"-I","-B",tool,"--root",self.root,"--step","p","q","--step","p","r"]
        proc = subprocess.run(cmd,cwd=self.root,capture_output=True,timeout=12)
        self.assertEqual(proc.returncode,2)
        self.assertEqual(proc.stderr,b"")
        row = json.loads(proc.stdout)
        self.assertIs(row["executed"],False)
        self.assertIs(row["passed"],False)
        self.assertIsNone(row["next_step"])
        return row["error"]

    def test_missing_helper(self):
        self.assertEqual(self.broken_package(False),"FileNotFoundError")

    def test_incompatible_helper(self):
        self.assertEqual(self.broken_package(True),"KeyError")
