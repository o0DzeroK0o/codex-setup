import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT=Path(__file__).resolve().parents[1]/"scripts/latency.py"


class LatencyTests(unittest.TestCase):
    def setUp(self):
        self.rows=[]
        for i in range(1,7):
            for arm in ("AB" if i%2 else "BA"):
                elapsed=(1000 if arm=="A" else 500)+i
                self.rows.append(dict(arm=arm,block=i,items=12,requests=12 if arm=="A" else 1,
                                      elapsed_us=elapsed,work_us=elapsed-30,errors=0,outcome="f"*64))
        self.plan=dict(plan_sha256="b"*64,input_sha256="c"*64,rows=self.rows)

    def run_sample(self,code=0):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"measure.json"
            path.write_text(json.dumps(self.plan))
            cmd=[sys.executable,"-I","-B",str(SCRIPT),str(path),"--blocks","6","--items","12",
                 "--outcome","f"*64,"--plan","b"*64,"--input","c"*64]
            proc=subprocess.run(cmd,timeout=10,capture_output=True)
            self.assertEqual(proc.returncode,code,(proc.stdout[:300],proc.stderr[:250]))
            row=json.loads(proc.stdout)
            self.assertIs(row["adoption_decided"],False)
            return row

    def test_equal_work(self):
        row=self.run_sample()
        self.assertEqual(row["lower_latency"],"B")
        self.assertEqual(row["counts"],dict(A=0,B=6,tie=0))
        self.assertEqual(row["metrics"]["A"]["median_us"],1003.5)
        self.assertAlmostEqual(row["reduction_pct"],100*500/1003.5,places=4)
        self.assertEqual(row["metrics"]["B"]["requests"],6)

    def test_noop_failure_and_skipped_work(self):
        old=self.rows[1].copy()
        for k,v in dict(items=11,requests=0,errors=1,work_us=0,elapsed_us=0,outcome="0"*64,work_too_long=1).items():
            mutated={"work_us":10000} if k=="work_too_long" else {k:v}
            self.rows[1]=dict(old,**mutated)
            self.assertNotIn("reduction_pct",self.run_sample(1))

    def test_missing_and_repeated(self):
        old=copy.deepcopy(self.rows)
        for rows in (old[:-1],old+old[:1],old[:2]+old[:2]+old[4:],old[::-1],old[1:2]+old[:1]+old[2:]):
            self.plan["rows"]=rows
            self.run_sample(1)

    def test_noise_and_tie(self):
        self.rows[0]["elapsed_us"]=2050
        self.assertIsNone(self.run_sample(3)["lower_latency"])
        for r in self.rows:
            r.update(elapsed_us=1000,work_us=990)
        self.assertEqual(self.run_sample(3)["counts"]["tie"],6)

    def test_order_effect(self):
        for r in self.rows:
            if r["block"]%2==0 and r["arm"]=="B":
                r["elapsed_us"]=1400
        row=self.run_sample(3)
        self.assertEqual(row["counts"],dict(A=3,B=3,tie=0))
        self.assertIsNone(row["lower_latency"])

    def test_regression(self):
        for r in self.rows:
            if r["arm"]=="B":
                r.update(elapsed_us=2000,work_us=1980)
        row=self.run_sample()
        self.assertEqual(row["lower_latency"],"A")
        self.assertLess(row["reduction_pct"],0)

    def test_missing_provenance(self):
        self.plan["input_sha256"]="0"*64
        self.run_sample(1)
        self.plan["input_sha256"]="c"*64
        self.plan["plan_sha256"]="x"*64
        self.run_sample(1)

    def test_type_and_finite(self):
        for value in (True,12.0,float("inf"),float("nan"),"12"):
            self.rows[0]["items"]=value
            self.run_sample(2)


if __name__=="__main__":
    unittest.main()
