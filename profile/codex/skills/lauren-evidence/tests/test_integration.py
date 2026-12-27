"""Exercise bundled drivers against temporary artifacts. No external site or account."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

HOME = Path(__file__).resolve().parents[3]
CLI = HOME/"skills/lauren-evidence/scripts/evidence.py"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.seen.append(self.path)
        body = b'{"ready":true}' if self.path=="/ok" else b'{"ready":false}'
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self,*args):
        pass


class Integration(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(dir=HOME/"visualizations")
        self.addCleanup(d.cleanup)
        self.directory = Path(d.name).relative_to(HOME)
        self.receipt = (self.directory/"receipt.json").as_posix()

    def file(self,name,data):
        rel = self.directory/name
        (HOME/rel).write_text(json.dumps(data),encoding="utf8")
        return rel.as_posix()

    def run_cli(self,*argv):
        p = subprocess.run([sys.executable,"-I","-B",str(CLI),*argv],cwd=HOME,timeout=45,
                           stdin=subprocess.DEVNULL,capture_output=True)
        self.assertEqual(p.returncode,0,(p.stderr[:150],p.stdout[:300]))
        self.assertIs(json.loads(p.stdout)["passed"],True)
        return json.loads(p.stdout)

    def check(self,plan,driver,*cases):
        actual = self.run_cli("capture",plan,"--driver",driver,"--out",self.receipt,*cases)
        row = self.run_cli("audit",plan,self.receipt,"--pin",actual["pin"])
        self.assertIs(row["executed"],False)
        self.assertEqual(row["verified_ids"],actual["verified_ids"])
        return row["verified_ids"]

    def test_state_driver(self):
        ids = self.check("skills/lauren-evidence/assets/retry-map.json","skills/lauren-statecheck/scripts/statecheck.py",
                         "--case","safe","skills/lauren-statecheck/assets/retry.json",
                         "--case","blind","skills/lauren-statecheck/assets/blind-retry.json")
        self.assertEqual(ids,["blind","safe"])

    def test_http_driver(self):
        server = ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread = threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        self.addCleanup(thread.join,2)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        server.seen = []
        driver = "skills/web-api-check/scripts/check.py"
        cases,args = [],[]
        for i,name in enumerate(("ok","broken")):
            req = self.file(name+".json",dict(url=f"http://127.0.0.1:{server.server_port}/{name}",
                                              status=200,json={"ready":True}))
            expected = dict(http_status=200,json_checked=True)
            if i:
                expected["reason"]="json_mismatch"
            oracle = self.file(name+"-expected.json",dict(exit=i,fields=expected))
            cases.append(dict(id=name,fixture=req,expect=oracle))
            args.extend(["--case",name,"api",req])
        plan = self.file("map.json",dict(feature="health",revision="v1",cases=cases,
                        sources=[Path(__file__).resolve().relative_to(HOME).as_posix()],harness=[driver]))
        self.assertEqual(self.check(plan,driver,*args),["broken","ok"])
        self.assertEqual(server.seen,["/ok","/broken"])

    def test_cli_driver(self):
        driver = "skills/lauren-verify/scripts/verify_cli.py"
        cases,args = [],[]
        for i,name in enumerate(("match","wrong")):
            req = self.file(name+".json",{"amount":1+i})
            checks = [dict(stream="stdout",mode="exact",found=not i,expected_count=1,actual_count=1),
                      dict(stream="stderr",mode="exact",found=True,expected_count=0,actual_count=0)]
            oracle = self.file(name+"-expected.json",dict(exit=i,fields=dict(actual_exit=0,checks=checks)))
            cases.append(dict(id=name,fixture=req,expect=oracle))
            args.extend(["--case",name,"--exact","--stdout-line","1","--",sys.executable,"-I","-B","-c",
                         "import sys,json;print(json.load(open(sys.argv[1]))['amount'])",req])
        plan = self.file("map.json",dict(feature="line",revision="v1",cases=cases,
                        sources=[Path(__file__).resolve().relative_to(HOME).as_posix()],harness=[driver]))
        self.assertEqual(self.check(plan,driver,*args),["match","wrong"])


if __name__=="__main__":
    unittest.main()
