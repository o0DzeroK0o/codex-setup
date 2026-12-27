"""Exercise real writes and a simulated Codex stdin contract in a disposable root."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Events(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        scripts = self.root/"skills/lauren-verify/scripts"
        scripts.mkdir(parents=True)
        for name in ("check_guides.py", "guide_hook.py"):
            shutil.copyfile(Path(__file__).with_name(name), scripts/name)
        self.cli = [sys.executable, "-I", "-B", "-S", scripts/"check_guides.py"]
        self.hook = self.cli[:-1] + [scripts/"guide_hook.py"]
        self.file = self.root/"AGENTS.md"
        self.file.write_text("ok")

    def test_event_contract(self):
        def send(code, path="AGENTS.md", checked=False, **kwargs):
            data = dict(hook_event_name="PostToolUse", tool_name="apply_patch",
                        cwd=str(self.root), tool_input={"command":"*** Update File: "+path})
            data.update(kwargs)
            r = subprocess.run(self.hook, input=json.dumps(data), cwd=self.root,
                               capture_output=True, text=True, timeout=12)
            self.assertEqual((r.returncode, bool(r.stderr)), (code, code == 2))
            if checked:
                self.assertEqual(json.loads(r.stdout), {"systemMessage": "Guide lint OK: " + path})
            else:
                self.assertEqual(r.stdout, "")
            return r.stderr
        send(0, checked=True)
        self.file.write_text("[x](missing)")
        send(0, "notes.md")
        send(0, "../AGENTS.md")
        send(0, cwd="elsewhere")
        send(0, tool_name="Bash")
        send(0, hook_event_name="PreToolUse")
        self.assertIn("lint failed", send(2))
        self.assertIn("Cannot check", send(2, tool_input={}))
        self.assertIn("unavailable", send(2, "skills/gone/SKILL.md"))
        self.file.write_text("fixed")
        send(0, checked=True)

    def test_real_file_change(self):
        for content, code in [("[x](missing)", 1), ("fixed", 0)]:
            with subprocess.Popen(self.cli+["--wait-change","5","AGENTS.md"], cwd=self.root,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as proc:
                self.assertEqual(proc.stderr.readline().strip(), "ready")
                self.file.with_name("other.md").write_text("ignore")
                self.file.write_text(content)
                out, err = proc.communicate(timeout=10)
                self.assertEqual(proc.returncode, code, err)
                self.assertEqual(json.loads(out)[0]["errors"], ["1: missing missing"] if code else [])
                print("real write", code, out.strip())
        r = subprocess.run(self.cli+["--wait-change","1","AGENTS.md"], cwd=self.root,
                           capture_output=True, timeout=6)
        self.assertEqual((r.returncode, r.stdout), (3, b""))


if __name__ == "__main__":
    unittest.main()
