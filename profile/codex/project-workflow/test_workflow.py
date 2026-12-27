import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

tool = Path(__file__).resolve().parent / "workflow.py"

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.area = tempfile.TemporaryDirectory()
        self.addCleanup(self.area.cleanup)
        self.root = Path(self.area.name).resolve()

    def call(self,*args,env=None):
        return subprocess.run([sys.executable,"-B",str(tool),*map(str,args)],capture_output=True,env=env)

    def test_plain_and_inherited_override(self):
        child = self.root / "child"
        child.mkdir()
        guide = self.root / "AGENTS.override.md"
        guide.touch()
        result = self.call("inspect",child)
        self.assertEqual(result.returncode,0)
        info=json.loads(result.stdout)
        self.assertEqual(info["git"],"none")
        self.assertIn(str(guide),info["instructions"])
        self.assertFalse(info["root_instructions"])
        self.assertEqual(list(child.iterdir()),[])

    def test_effective_guides_select_one_nonempty_file_per_directory(self):
        child = self.root / "child"
        child.mkdir()
        base = self.root / "AGENTS.md"
        preferred = self.root / "AGENTS.override.md"
        local = child / "AGENTS.md"
        blank = child / "AGENTS.override.md"
        for guide in (base, preferred, local):
            guide.write_text("Use this guide.")
        blank.write_text("  ", encoding="utf-8-sig")
        report = json.loads(self.call("inspect", child).stdout)
        self.assertEqual(report["effective_instructions"][-2:], [str(preferred), str(local)])
        self.assertIn(str(base), report["instructions"])
        self.assertIn(str(blank), report["instructions"])

    def test_existing_repo_parent_and_linked_worktree(self):
        def git(*args):
            subprocess.run(["git","-C",str(self.root),*map(str,args)],check=True,capture_output=True)
        git("init","-q")
        git("-c","user.name=Fixture","-c","user.email=fixture@example.invalid",
            "commit","--allow-empty","-qm","Fixture")
        child = self.root / "child"
        child.mkdir()
        self.assertEqual(json.loads(self.call("inspect",self.root).stdout)["git"],"root")
        self.assertEqual(json.loads(self.call("inspect",child).stdout)["git"],"parent")
        checkout=self.root/"linked"
        git("worktree","add","--detach","-q",checkout)
        self.assertEqual(json.loads(self.call("inspect",checkout).stdout)["git"],"worktree")

    def test_git_errors(self):
        for folder in (self.root, self.root/"broken"):
            folder.mkdir(exist_ok=True)
            env=dict(os.environ)
            if folder==self.root:
                env["PATH"]=str(self.root)
            else:
                (folder/".git").write_text("gitdir: missing")
            result=self.call("inspect",folder,env=env)
            self.assertEqual(result.returncode,2)
            self.assertEqual(json.loads(result.stdout)["git"],"unknown")

    def test_setup_files_and_journal_via_cli(self):
        journal = "2026-12-07-090501-thiet-lap-quy-trinh.md"
        result = self.call("verify-setup", self.root, journal)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing docs/README.md", json.loads(result.stdout)["errors"])
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "AGENTS.md").write_bytes(self.call("template").stdout)
        (self.root / ".gitignore").touch()
        docs = self.root / "docs"
        docs.mkdir()
        (docs / "README.md").write_text(f"[Setup]({journal})")
        (docs / journal).write_text("Verified setup.")
        self.assertEqual(self.call("verify-setup", self.root, journal).returncode, 0)
        self.assertEqual(self.call("verify-setup", self.root, "../AGENTS.md").returncode, 1)
        index = docs / "README.md"
        for text in (journal, f"![Screenshot]({journal})", f"`[Run]({journal})`",
                     f"[Run](archive/{journal})", f"[Run](https://example.invalid/{journal})"):
            with self.subTest(text=text):
                index.write_text(text)
                failure = self.call("verify-setup", self.root, journal)
                self.assertEqual(failure.returncode, 1)
                self.assertIn(f"Link to {journal} from docs/README.md", json.loads(failure.stdout)["errors"])
        index.write_text(f'[Other](old.md)\n[Run](<./{journal}#summary> "Journal")')
        self.assertEqual(self.call("verify-setup", self.root, journal).returncode, 0)
        (docs / journal).write_text("  ")
        self.assertIn("Missing or empty journal", json.loads(self.call("verify-setup", self.root, journal).stdout)["errors"])

    def test_full_template_and_missing_rule(self):
        raw=self.call("template").stdout
        self.assertEqual(raw,(tool.parent/"project-template.md").read_bytes())
        candidate=self.root/"AGENTS.md"
        candidate.write_bytes(b"# Project\n"+raw.replace(b"\n",b"\r\n"))
        self.assertEqual(self.call("verify-template",candidate).returncode,0)
        lines=raw.splitlines(keepends=True)
        candidate.write_bytes(b"".join(lines[:-1]))
        self.assertEqual(self.call("verify-template",candidate).returncode,1)

if __name__=="__main__":
    unittest.main()
