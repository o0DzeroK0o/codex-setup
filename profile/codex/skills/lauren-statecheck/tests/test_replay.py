import importlib.util
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/statecheck.py"
REPLAY = ROOT / "scripts/replay_retry.py"


def invoke(*args):
    return subprocess.run([sys.executable, "-I", "-B", *map(str, args)],
                          capture_output=True, timeout=15, stdin=subprocess.DEVNULL)


class ReplayTests(unittest.TestCase):
    def test_reopen(self):
        p = invoke(REPLAY)
        self.assertEqual(p.returncode, 0, p.stderr)
        report = json.loads(p.stdout)
        self.assertEqual(report["scope"], "local_fixture")
        cases = report["cases"]
        self.assertEqual(set(cases), {"blind","reused","absent","partial","conflict","unavailable","normal"})
        self.assertEqual(cases["blind"]["records"], 2)
        self.assertEqual(cases["blind"]["model_exit"], 1)
        self.assertEqual(cases["blind"]["observations"], ["lose_ack","blind_retry"])
        self.assertEqual(cases["reused"]["observations"], ["lose_ack","read_back","reuse"])
        for name in ("normal","reused","absent"):
            self.assertEqual(cases[name]["records"], 1)
            self.assertTrue(cases[name]["exact"])
            self.assertEqual(cases[name]["repeat"], "reuse")
        for name in ("conflict","partial","unavailable"):
            self.assertEqual(cases[name]["decision"], "hold")
            self.assertTrue(cases[name]["unchanged"])
        self.assertEqual(cases["absent"]["decision"], "create")
        self.assertEqual(cases["reused"]["model_exit"], 0)
        self.assertEqual(cases["normal"]["model_exit"], 0)

    def test_incomplete_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"log.json"
            p.write_text('[{"action":"lose_ack","observed":{"phase":"unknown","copies":"one"}}]')
            proc = invoke(CLI, ROOT/"assets/retry.json", "--trace", p)
            self.assertEqual(proc.returncode, 3, proc.stdout)
            row = json.loads(proc.stdout)
            self.assertFalse(row["trace"]["terminal"])
            self.assertEqual(row["trace"]["matched"],1)
            self.assertFalse(row["passed"])

    def test_unmatched_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = json.loads((ROOT/"assets/retry.json").read_bytes())
            m["terminal"].append({"phase":"never"})
            path = Path(tmp)/"spec.json"
            path.write_text(json.dumps(m))
            proc = invoke(CLI,path)
            self.assertEqual(proc.returncode,1)
            self.assertEqual(json.loads(proc.stdout)["unreached_terminals"], [1])

    def test_budget_and_chart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"spec.json"
            for bad in ("0","5001","1.5"):
                self.assertEqual(invoke(CLI,ROOT/"assets/retry.json","--limit",bad).returncode,2)
            for data in (b"", b" "*262145, b"\xff"):
                path.write_bytes(data)
                self.assertEqual(invoke(CLI,path).returncode,2)
            self.assertEqual(invoke(CLI,path.with_name("absent")).returncode,2)
            m = dict(initial={"n":"0"}, actions={"inc"+str(i):{"when":{"n":str(i)},"set":{"n":str(i+1)}} for i in range(32)},
                     forbid={"bad":{"n":"x1"}},require={"last":{"n":"32"}},terminal=[{"n":"32"}])
            path.write_text(json.dumps(m))
            proc = invoke(CLI,path,"--mermaid","--limit","5000")
            self.assertEqual(proc.returncode,0)
            self.assertEqual(json.loads(proc.stdout)["chart_omitted"],"over_chart_limit")

    def test_all_small_graphs(self):
        # All-pairs shortest paths for the 511 three-vertex graphs with at least one edge.
        mod = importlib.util.spec_from_file_location("statecheck", CLI)
        driver = importlib.util.module_from_spec(mod)
        mod.loader.exec_module(driver)
        vertices = range(3)
        pairs = list(itertools.product(vertices,repeat=2))
        for mask in range(1,512):
            arcs = [edge for i,edge in enumerate(pairs) if mask & (1 << i)]
            dist = [[0 if i==j else 1 if (i,j) in arcs else 99 for j in vertices] for i in vertices]
            for k,i,j in itertools.product(vertices, repeat=3):
                dist[i][j] = min(dist[i][j],dist[i][k]+dist[k][j])
            reachable = [i for i in vertices if dist[0][i]<99]
            goals = {str(i):dict(x=str(i)) for i in vertices}
            rules = {f"a{i}{j}":{"when":goals[str(i)],"set":goals[str(j)]} for i,j in arcs}
            spec = dict(initial=goals["0"],actions=rules,require=goals,forbid=goals,terminal=[])
            driver.validate(spec)
            row = driver.explore(spec,3,False)
            self.assertEqual(row["states"],len(reachable))
            self.assertEqual(row["transitions"],sum(i in reachable for i,j in arcs))
            self.assertEqual(row["missing_targets"],[str(i) for i in vertices if i not in reachable])
            self.assertEqual(row["unexercised"],sorted(f"a{i}{j}" for i,j in arcs if i not in reachable))
            for i in reachable:
                actions = row["violations"][str(i)]["actions"]
                self.assertEqual(len(actions),dist[0][i])
                pos = 0
                for a in actions:
                    self.assertIn(a,rules)
                    self.assertEqual(int(a[1]),pos)
                    pos = int(a[2])
                self.assertEqual(pos,i)


if __name__ == "__main__":
    unittest.main()
