import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI=Path(__file__).resolve().parents[1]/"scripts/python_review.py"


class Review(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.home=Path(d.name)

    def file(self,name,body):
        (self.home/name).write_text(body,encoding="utf8")
        return name

    def run_tool(self,code,*args):
        p=subprocess.run([sys.executable,"-I","-B",str(CLI),*args],cwd=self.home,
                         timeout=8,stdin=subprocess.DEVNULL,capture_output=True)
        self.assertEqual(p.returncode,code,(p.stdout[:400],p.stderr[:200]))
        data=json.loads(p.stdout)
        self.assertFalse(data["runtime_verified"])
        return data

    def compare(self,a,b,code=1):
        out=self.run_tool(code,"compare",self.file("a.py",a),self.file("b.py",b))
        return {row["kind"] for row in out["findings"]}

    def test_guard(self):
        old="def test_price():\n    enabled and verify(42)\n    if enabled: check.assertEqual(actual, 42)\n"
        self.assertIn("changed_flow",self.compare(old,old.replace("if enabled","if False")))

    def test_assertion_replaced(self):
        old="async def test_value():\n    check.assertEqual(\n        await value(),\n        42)\n"
        self.assertIn("changed_assertion",self.compare(old,old.replace("42","43")))
        self.assertIn("changed_assertion",self.compare(old,old.replace("Equal","Greater")))
        self.assertIn("changed_assertion",self.compare("def test_x():\n    assert x\n","def test_x():\n    assert True\n"))

    def test_removed_test_and_shadowing(self):
        a="class Example:\n    def test_x(self):\n        assert ok\n"
        self.assertIn("removed_test",self.compare(a,""))
        self.assertIn("duplicate_test",self.compare(a,a+a))

    def test_silent_early_exit_and_decorator(self):
        a="def test_x():\n    assert valid()\n"
        self.assertIn("changed_flow",self.compare(a,a.replace("assert","return\n    assert")))
        self.assertIn("selection",self.compare(a,"@pytest.mark.skip\n"+a))
        self.assertIn("selection",self.compare(a,a.replace("assert","pytest.skip()\n    assert")))
        self.assertIn("selection",self.compare(a,"pytestmark = pytest.mark.skip\n"+a))

    def test_new_skip(self):
        self.assertIn("selection",self.compare("","@unittest.skip('blocked')\nclass Probe:\n    def test_x(self): pass\n"))

    def test_nonsemantic_changes(self):
        a="def test_x():\n    assert val == 'x'\n"
        b='def test_x():\n\n    assert (val=="x")\n'
        self.assertEqual(self.compare(a,b,0),set())
        self.assertEqual(self.compare("","def test_new():\n    assert ok\n",0),set())

    def test_context_and_comment(self):
        a="def test_x():\n    # verify price in cents\n    x=amount(4)\n    assert x>0\n"
        kinds=self.compare(a,a.replace("amount(4)","amount(0)"))
        self.assertIn("changed_inputs",kinds)
        self.assertIn("nearby_comment",kinds)

    def test_ignores_code_in_strings_and_does_not_run(self):
        body="open('side_effect','w').close()\nmsg='def test_x(): assert True'\n"
        self.assertEqual(self.compare(body,"",0),set())
        self.assertFalse((self.home/"side_effect").exists())

    def test_rejects_malformed_and_missing(self):
        for s in ("if !:","x=1\x00","    broken()"):
            self.run_tool(2,"compare",self.file("a.py",""),self.file("b.py",s))
        self.run_tool(2,"depth","absent.py")
        self.run_tool(2,"depth",self.file("short.py","pass\n"),"--line","2")

    def test_depth(self):
        a="def total():\n    return max(123,\n                    456)\n"
        data=self.run_tool(0,"depth",self.file("a.py",a),"--line","3")
        self.assertEqual(data["lines"],[dict(line=3,depth=1,kind="continuation")])
        b="def f():\n\tif x:\n\t\tif y:\n\t\t\tif z:\n\t\t\t\twork()\n"
        row=self.run_tool(0,"depth",self.file("b.py",b),"--line","5")
        self.assertEqual(row["lines"],[dict(line=5,depth=4,kind="statement")])

    def test_continuation_text(self):
        s='x="""first\n                   test\nlast"""\n# note\n'
        data=self.run_tool(0,"depth",self.file("s.py",s),"--line","2","--line","4")
        self.assertEqual([r["kind"] for r in data["lines"]],["string","comment"])

    def test_flow_and_assertion_separate(self):
        old="def test_value():\n    if enabled:\n        assert value()==42\n"
        self.assertEqual(self.compare(old,old.replace("42","43")),{"changed_assertion"})
        self.assertIn("changed_flow",self.compare(old,old.replace("if enabled:","if enabled:\n        pass\n    else:")))

    def test_module_skip_marker(self):
        old="def test_a():\n    assert ready\n"
        self.assertIn("selection",self.compare(old,"__test__ = False\n"+old))
        self.assertIn("selection",self.compare(old,"def load_tests(*args): return []\n"+old))


if __name__=="__main__":
    unittest.main()
