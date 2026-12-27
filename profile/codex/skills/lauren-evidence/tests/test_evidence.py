"""Integration checks of the public CLI. Only the test process chooses executable files."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1]/"scripts/evidence.py"
DRIVER = '''from pathlib import Path
import json,sys
p = Path(sys.argv[1])
Path("ran.txt").open("a").write(p.name+"\\n")
value = int(p.read_text())
print(json.dumps(dict(passed=value>0, value=value, secret="DO_NOT_COPY")))
raise SystemExit(int(value<=0))
'''


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan = dict(feature="amount", revision="r1", sources=["src.txt"], harness=["check.py"],
                         cases=[dict(id="positive",fixture="plus.txt",expect="plus.json"),
                                dict(id="zero",fixture="zero.txt",expect="zero.json")])
        self.write("src.txt","v1")
        self.write("check.py", DRIVER)
        self.write("map.json",self.plan)
        for name,x in (("plus",1),("zero",0)):
            self.write(name+".txt",str(x))
            self.write(name+".json",dict(exit=int(x==0),fields=dict(value=x)))
        self.args = ["--case","positive","plus.txt","--case","zero","zero.txt"]

    def write(self, name, value):
        (self.root/name).write_text(value if isinstance(value,str) else json.dumps(value),encoding="utf8")

    def call(self, code, *args):
        proc = subprocess.run([sys.executable,"-I","-B",str(CLI),*args],cwd=self.root,
                              stdin=subprocess.DEVNULL,capture_output=True,timeout=15)
        self.assertEqual(proc.returncode,code,(proc.stdout[:400],proc.stderr[:400]))
        self.assertNotIn(b"DO_NOT_COPY",proc.stdout+proc.stderr)
        row = json.loads(proc.stdout)
        self.assertIs(row["passed"], code==0)
        return row

    def capture(self, code=0, args=None, driver="check.py", extra=()):
        return self.call(code,"capture","map.json","--driver",driver,"--out","run.json",
                         *extra,*(self.args if args is None else args))

    def audit(self,pin,code=0):
        return self.call(code,"audit","map.json","run.json","--pin",pin)

    def test_complete_and_read_only(self):
        p = self.capture()["pin"]
        receipt = (self.root/"run.json").read_bytes()
        self.assertEqual(hashlib.sha256(receipt).hexdigest(),p)
        self.assertNotIn(b"DO_NOT_COPY",receipt)
        self.assertEqual(self.audit(p)["verified_ids"],["positive","zero"])
        self.audit(p)
        self.capture(2)
        self.assertEqual((self.root/"run.json").read_bytes(),receipt)
        self.assertEqual((self.root/"ran.txt").read_text().splitlines(),["plus.txt","zero.txt"])

    def test_stale_each_role(self):
        pin = self.capture()["pin"]
        for path,role in [("src.txt","source"),("check.py","harness"),("plus.txt","fixture"),
                          ("zero.json","expect"),("map.json","map")]:
            f = self.root/path
            old = f.read_bytes()
            f.write_bytes(old+b" ")
            self.assertIn(role,self.audit(pin,1)["stale"])
            f.write_bytes(old)
        self.audit(pin)

    def test_modified_receipt(self):
        pin = self.capture()["pin"]
        self.audit("0"*64,1)
        f = self.root/"run.json"
        r = json.loads(f.read_bytes())
        del r["results"]["zero"]
        self.write("run.json",r)
        self.audit(pin,1)
        self.audit(hashlib.sha256(f.read_bytes()).hexdigest(),1)

    def test_incomplete_or_wrong_case(self):
        for args in [self.args[:3],self.args+self.args[:3],self.args[:4]+["x","zero.txt"],
                     ["--case","positive","zero.txt"]+self.args[3:]]:
            self.capture(2,args=args)
        self.assertFalse((self.root/"ran.txt").exists())

    def test_manifest_not_executable(self):
        self.write("map.json",dict(self.plan,command="check.py"))
        self.capture(2)
        self.write("map.json",dict(self.plan,cases=self.plan["cases"]*2))
        self.capture(2)
        self.write("map.json",dict(self.plan,cases=self.plan["cases"][:1]))
        self.capture(2,args=self.args[:3])
        self.write("map.json",self.plan)
        self.write("other.py",DRIVER)
        self.capture(2,driver="other.py")
        self.assertFalse((self.root/"ran.txt").exists())

    def test_path_and_shape(self):
        for name in ["../src.txt","C:/windows/x","./src.txt","src.txt:ads","/tmp/path","dir\\\\x","NUL","",False]:
            self.write("map.json",dict(self.plan,sources=[name]))
            self.capture(2)
        self.write("map.json",self.plan)
        for value in ('{"exit":0,"exit":0,"fields":{"value":1}}',dict(exit=False,fields={"value":1}),
                      dict(exit=0,fields={}),dict(exit=0,fields={"passed":True}),dict(exit=2,fields={"x":2})):
            self.write("plus.json",value)
            self.capture(2)
        self.assertFalse((self.root/"ran.txt").exists())

    def test_mismatch_and_type(self):
        self.write("plus.json",dict(exit=0,fields={"value":True}))
        self.capture(1)
        self.assertFalse((self.root/"run.json").exists())
        self.write("plus.json",dict(exit=0,fields={"value":2}))
        self.capture(1)

    def test_mixed_signals(self):
        for report in [{"passed":False},{"passed":True,"status":"failed"},{"passed":True,"skipped":1},
                       {"passed":True,"complete":False},{"status":"passed","runs":[{"status":"failed"}]},
                       {"passed":True,"errors":1},{"status":"passed","runs":[]},{"passed":1},{}]:
            self.write("check.py","import json\nprint(json.dumps("+repr(dict(report,value=1))+"))")
            self.capture(1)
            self.assertFalse((self.root/"run.json").exists())

    def test_stderr_and_extra_output(self):
        for line in ("print('late')","print('error',file=sys.stderr)",'print("x"*300000)'):
            self.write("check.py","import sys\n"+line+"\n"+DRIVER)
            self.capture(1)

    def test_failed_substep_and_weak_control(self):
        for extras in ("runs=[dict(status='passed',blocked=1)]", "expected_failures=1",
                       "checks=[dict(found=False)]", "trace=dict(terminal=False)", "ran=0,successful_ids=[]"):
            self.write("check.py",DRIVER.replace("dict(passed=", "dict("+extras+",passed="))
            self.capture(1)
        self.write("check.py",DRIVER)
        self.write("zero.json",dict(exit=1,fields={"status":"failed"}))
        self.capture(2)

    def test_no_driver_execution_on_map_drift(self):
        pin = self.capture()["pin"]
        self.write("check.py", "open('unwanted','w').close()")
        self.audit(pin,1)
        self.assertFalse((self.root/"unwanted").exists())

    def test_execution_drift_stops_next_case(self):
        self.write("check.py","from pathlib import Path\nPath('src.txt').write_text('v2')\n"+DRIVER)
        self.assertIn("source",self.capture(1)["stale"])
        self.assertEqual((self.root/"ran.txt").read_text().splitlines(),["plus.txt"])
        self.assertFalse((self.root/"run.json").exists())

    def test_timeout(self):
        self.write("check.py","import time\ntime.sleep(5)\n"+DRIVER)
        self.capture(2,extra=("--timeout","1"))
        self.assertFalse((self.root/"ran.txt").exists())

    def test_missing_and_out_of_scope(self):
        self.write("map.json",dict(self.plan,sources=["absent.py"]))
        self.capture(2)
        self.write("map.json",self.plan)
        self.call(2,"capture","map.json","--driver","check.py","--out","../other.json",*self.args)
        self.assertFalse((self.root/"ran.txt").exists())


if __name__ == "__main__":
    unittest.main()
