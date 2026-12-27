import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class Guides(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.file = self.root/"demo"/"SKILL.md"
        self.file.parent.mkdir()
        self.header = "---\nname: demo\ndescription: example\n---\n"

    def invoke(self, code, *args):
        cli = Path(__file__).resolve().with_name("check_guides.py")
        r = subprocess.run([sys.executable, "-B", cli, *args], cwd=self.root,
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(r.returncode, code, r.stderr + r.stdout)
        if code == 2:
            self.assertIn("error:", r.stderr)
            return
        return json.loads(r.stdout)[0]

    def test_link(self):
        self.file.write_text(self.header+"[tool](tool.py)")
        self.assertIn("missing tool.py", self.invoke(1,"demo/SKILL.md")["errors"][0])
        self.file.with_name("tool.py").write_text("raise SystemExit(99)")
        result = self.invoke(0,"demo/SKILL.md")
        self.assertEqual((result["references"],result["errors"]), (1,[]))

    def test_agents(self):
        (self.root/"AGENTS.md").write_text("`vc-01-test`")
        self.assertIn("skills/vc-01-test/SKILL.md",self.invoke(1,"AGENTS.md")["errors"][0])

    def test_metadata(self):
        self.file.write_text(self.header.replace("demo","wrong")+"body")
        self.assertEqual(self.invoke(1,"demo/SKILL.md")["errors"],["invalid name"])

    def test_escape(self):
        self.file.write_text(self.header+"[x](%2e%2e/private)")
        self.assertIn("unsafe",self.invoke(1,"demo/SKILL.md")["errors"][0])

    def test_input(self):
        self.file.write_bytes(bytes([255]))
        for arg in ("demo/SKILL.md","../AGENTS.md","missing/AGENTS.md","random.py"):
            self.invoke(2,arg)
        self.invoke(2)


    def test_example(self):
        self.file.write_text(self.header+"Example: `[x](fake)` [y](real)")
        self.assertEqual(self.invoke(1,"demo/SKILL.md")["errors"],["5: missing real"])

    def test_all(self):
        (self.root/"AGENTS.md").write_text("ok")
        (self.root/"skills").mkdir()
        self.file.parent.rename(self.root/"skills/demo")
        guide = self.root/"skills/demo/SKILL.md"
        guide.write_text(self.header+"body")
        self.invoke(0,"--all")
        guide.write_text("broken")
        self.invoke(1,"--all")
        self.invoke(2,"--all","AGENTS.md")

    def test_repair(self):
        self.file.write_text(self.header+"[note](notes.md)")
        self.assertEqual(self.invoke(1,"demo/SKILL.md")["errors"],["5: missing notes.md"])
        self.file.with_name("notes.md").write_text("sample")
        self.assertEqual(self.invoke(0,"demo/SKILL.md")["errors"],[])
        self.invoke(2,"--wait-change","0","demo/SKILL.md")


if __name__ == "__main__":
    unittest.main()
