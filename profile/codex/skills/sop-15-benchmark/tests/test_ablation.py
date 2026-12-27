"""Cases use distinct arms and unsorted scores so wrong medians are visible."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/ablation.py"
KEYS = [g + str(i) for g in "ABC" for i in (1,2,3)]
ROWS = [f"{slot}:r{i}:p:clean:pass:{n}" for i,(slot,n) in enumerate(zip(KEYS,(0,10,1,9,2,5,8,0,10)))]


class Ledger(unittest.TestCase):
    def check(self, rows, rc, plan="p"):
        r = subprocess.run([sys.executable,"-I","-B",str(CLI),plan,*rows],capture_output=True,timeout=12)
        self.assertEqual(r.returncode, rc, r.stdout)
        self.assertFalse(r.stderr)
        data = json.loads(r.stdout)
        self.assertIs(data["ledger_only"], True)
        if data.get("issues") or rc == 2:
            self.assertNotIn("median", data)
        return data

    def test_medians(self):
        result = self.check(ROWS,0)
        self.assertEqual(result, dict(ledger_only=True,received=9,issues=[],failed=[],median=dict(A=1,B=5,C=8)))
        self.assertEqual(result, self.check(ROWS[::-1],0))

    def test_mandatory(self):
        for score in ("10","-"):
            result = self.check(ROWS[:-1]+["C3:x:p:clean:fail:"+score],1)
            self.assertEqual((result["failed"],result["median"]), (["C3"],dict(A=1,B=5)))

    def test_missing(self):
        self.assertEqual(self.check(ROWS[:-1],1)["issues"], ["missing:C3"])

    def test_duplicated(self):
        self.assertEqual(self.check(ROWS+["B2:x:p:clean:pass:1"],1)["issues"],["duplicate:B2"])

    def test_reuse(self):
        rows = ROWS[:-1]+["C3:r0:p:clean:pass:1"]
        result = self.check(rows,1)
        self.assertEqual(result["issues"],["reused_session:A1","reused_session:C3"])
        self.assertEqual(result,self.check(rows[::-1],1))

    def test_unverified(self):
        for ending in ("p:leak:pass:9","p:unknown:pass:9","p:clean:unknown:-"):
            self.assertEqual(self.check(ROWS[:-1]+["C3:x:"+ending],1)["issues"],["unverified:C3"])

    def test_plan(self):
        self.assertEqual(self.check(ROWS[:-1]+["C3:x:y:clean:pass:10"],1)["issues"],["setup:C3"])

    def test_no_score(self):
        self.assertEqual(self.check(ROWS[:-1]+["C3:x:p:clean:pass:-"],1)["issues"],["missing_score:C3"])

    def test_malformed(self):
        for row in ("C3:x:p:clean:pass:11","C3:x:p:clean:pass","C3:-:p:clean:pass:1","C3:x:p:clean:pass:1.5"):
            with self.subTest(row=row):
                self.check(ROWS[:-1]+[row],2)
        self.check(ROWS,2,"-")
