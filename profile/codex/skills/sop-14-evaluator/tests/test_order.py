import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT/"scripts/order.py"
SAMPLE = ROOT/"assets/order.json"


class OrderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"input.json"
        self.votes = Path(tmp.name)/"votes.json"
        self.plan = json.loads(SAMPLE.read_bytes())
        self.save(self.path,self.plan)

    def save(self,path,value):
        path.write_text(json.dumps(value),encoding="utf8")

    def invoke(self,code,*args):
        r = subprocess.run([sys.executable,"-I","-B",str(CLI),*args],timeout=8,
                           capture_output=True,stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode,code,r.stdout[:200]+r.stderr[:200])
        return json.loads(r.stdout)

    def panels(self):
        self.pin = self.invoke(0,"freeze",self.path)["pin"]
        self.panels_raw = [self.invoke(0,"present",self.path,"--pin",self.pin,"--round",i) for i in ("1","2")]
        return [{item["question"]:item for item in panel["items"]} for panel in self.panels_raw]

    def rows(self,picker):
        return [dict(ticket=r["ticket"],pick=picker(r),reason="Direct comparison of the two answers")
                for panel in self.panels_raw for r in panel["items"]]

    def score(self,rows,code=0):
        self.save(self.votes,rows)
        return self.invoke(code,"tally",self.path,"--pin",self.pin,"--votes",self.votes)

    def test_blind_order(self):
        first,second = self.panels()
        self.assertEqual(len(first),3)
        tickets = set()
        for q,item in first.items():
            self.assertEqual(set(item),{"ticket","question","A","B"})
            self.assertEqual((item["A"],item["B"]),(second[q]["B"],second[q]["A"]))
            tickets.update([item["ticket"],second[q]["ticket"]])
        self.assertEqual(len(tickets),6)
        for hidden in [self.plan["salt"],self.pin,"baseline","candidate","receipt","identical","limits"]:
            self.assertNotIn(hidden,json.dumps(self.panels_raw))
        self.assertEqual((first,second),tuple(self.panels()))

    def test_first_position_bias(self):
        self.panels()
        row = self.score(self.rows(lambda x:"A"))
        self.assertEqual(row["assigned"],3)
        self.assertEqual(row["counts"],dict(baseline=0,candidate=0,tie=3))
        self.assertEqual(row["position_flips"],2)
        self.assertEqual(row["identical_preference"],1)
        self.assertIsNone(row["longer_win_rate"])
        self.assertFalse(row["adoption_decided"])

    def test_stable_longer_and_tied(self):
        self.panels()
        row = self.score(self.rows(lambda x:"tie" if x["A"]==x["B"] else
                                   "A" if len(x["A"])>len(x["B"]) else "B"))
        self.assertEqual(row["counts"],dict(baseline=1,candidate=1,tie=1))
        self.assertEqual((row["longer_wins"],row["different_length_wins"]),(2,2))
        self.assertEqual(row["longer_win_rate"],1)
        self.assertEqual(row["position_flips"],0)
        self.assertEqual(row["identical_preference"],0)

    def test_all_vote_combinations(self):
        self.plan["pairs"]=self.plan["pairs"][:1]
        self.save(self.path,self.plan)
        panels=self.panels()
        base=self.plan["pairs"][0]["baseline"]
        for left,right in itertools.product(("A","B","tie"),repeat=2):
            rows=self.rows(lambda x:"tie")
            rows[0]["pick"],rows[1]["pick"]=left,right
            report=self.score(rows)
            a,b=[next(iter(panel.values())) for panel in panels]
            winner="tie"
            if "tie" not in (left,right) and a[left]==b[right]:
                winner="baseline" if a[left]==base else "candidate"
            self.assertEqual(report["counts"][winner],1)
            self.assertEqual(sum(report["counts"].values()),1)

    def test_missing_or_repeated(self):
        self.panels()
        rows=self.rows(lambda x:"tie")
        incomplete=self.score(rows[1:],1)
        self.assertEqual(incomplete["missing"],1)
        self.assertNotIn("counts",incomplete)
        self.score(rows+[rows[0]],2)
        for change in ({"ticket":"unknown"},{"pick":"baseline"},{"reason":"  "},{"pick":True}):
            self.score(rows[1:]+[dict(rows[0],**change)],2)

    def test_changed_plan(self):
        self.panels()
        self.plan["criteria"]+=" changed"
        self.save(self.path,self.plan)
        self.assertEqual(self.score(self.rows(lambda x:"tie"),1)["error"],"plan_changed")
        self.invoke(1,"present",self.path,"--pin",self.pin,"--round","1")

    def test_invalid_private_data(self):
        for broken in (dict(self.plan,pairs=[]),dict(self.plan,pairs=self.plan["pairs"]*2),
                       dict(self.plan,salt="x"),dict(self.plan,criteria=False),dict(self.plan,script="abc")):
            self.save(self.path,broken)
            self.invoke(2,"freeze",self.path)
        self.path.write_text('{"salt":1,"salt":2}')
        self.invoke(2,"freeze",self.path)


if __name__=="__main__":
    unittest.main()
