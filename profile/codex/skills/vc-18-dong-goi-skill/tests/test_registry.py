"""Project-specific Skill visibility. No use of the user's account or model."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "scripts"
SCRIPT = TOOLS / "check_registry.py"
REG = runpy.run_path(str(SCRIPT))
PROBE = runpy.run_path(str(TOOLS / "probe_loading.py"))
NAME = "vc-01-review"


class Registry(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.cwd = self.root / "project"
        self.cwd.mkdir()
        self.skills = self.root / "config/skills"
        self.path = self.skills / NAME / "SKILL.md"
        self.path.parent.mkdir(parents=True)
        self.path.write_text(f"---\nname: {NAME}\ndescription: Toy demo\n---\nCheck one toy.\n", encoding="utf8")
        self.hit = dict(name=NAME, path=str(self.path), enabled=True)
        self.row = dict(cwd=str(self.cwd), skills=[self.hit], errors=[])

    def check(self, **changes):
        return REG["compare"]([dict(self.row, **changes)], self.cwd, self.skills, [NAME])

    def issue(self, kind, **changes):
        report = self.check(**changes)
        self.assertEqual(report["matched"], [])
        self.assertEqual(report["issues"], [dict(name=NAME, reason=kind)])

    def test_exact(self):
        self.assertEqual(self.check()["matched"], [NAME])
        self.assertEqual(self.check()["issues"], [])

    def test_absent_entry(self):
        self.issue("missing", skills=[])

    def test_missing_disk_file(self):
        self.path.unlink()
        self.issue("missing_file")

    def test_renamed(self):
        self.issue("missing", skills=[dict(self.hit, name="vc-01-other")])

    def test_different_root(self):
        self.issue("wrong_path", skills=[dict(self.hit, path=str(self.root / NAME / "SKILL.md"))])

    def test_duplicate_entries(self):
        self.issue("ambiguous", skills=[self.hit, self.hit])

    def test_duplicate_project(self):
        shadow = dict(self.hit, path=str(self.cwd / ".agents/skills" / NAME / "SKILL.md"))
        self.issue("ambiguous", skills=[shadow, self.hit])
        self.issue("ambiguous", skills=[self.hit, shadow])

    def test_disabled_shadow(self):
        self.issue("ambiguous", skills=[self.hit, dict(self.hit, enabled=False)])

    def test_disabled(self):
        self.issue("disabled", skills=[dict(self.hit, enabled=False)])

    def test_typed_enabled(self):
        for value in (1, 0, "true", None, [], {}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.check(skills=[dict(self.hit, enabled=value)])

    def test_missing_fields(self):
        for key in ("name", "path", "enabled"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(skills=[{k:v for k,v in self.hit.items() if k != key}])

    def test_bad_path(self):
        for path in ("", "SKILL.md", None, "a\0b", str(self.cwd/".."/"SKILL.md")):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.check(skills=[dict(self.hit, path=path)])

    def test_wrong_project(self):
        with self.assertRaises(ValueError):
            self.check(cwd=str(self.root))

    def test_ambiguous_response(self):
        for data in ([], [self.row, self.row], [None], None, {}, [[self.row]]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                REG["compare"](data, self.cwd, self.skills, [NAME])

    def test_errors_even_when_found(self):
        with self.assertRaises(ValueError):
            self.check(errors=[{"message":"PRIVATE"}])

    def test_malformed_lists(self):
        for changes in (dict(errors=None), dict(errors=""), dict(skills={}), dict(skills=[None])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.check(**changes)

    def test_independent_expectations(self):
        for names in ([], [NAME, NAME], ["../skill"], ["/any"], [""], ["X"], ["a"*65], [None], NAME):
            with self.subTest(names=names), self.assertRaises(ValueError):
                REG["compare"]([self.row], self.cwd, self.skills, names)

    def test_unrelated_records_and_fields(self):
        extra = dict(name="misc", path=str(self.root/"misc/SKILL.md"), enabled=False, hint="PRIVATE")
        result = self.check(skills=[extra, dict(self.hit, future=True)])
        self.assertEqual(result["matched"], [NAME])
        self.assertNotIn("PRIVATE", json.dumps(result))

    def test_multiple_names(self):
        result = REG["compare"]([self.row], self.cwd, self.skills, ["other", NAME])
        self.assertEqual(result["matched"], [NAME])
        self.assertEqual(result["issues"], [dict(name="other", reason="missing_file")])

    def cli(self, code, *names):
        env = PROBE["environment"](self.root, os.environ)
        run = subprocess.run([sys.executable, "-I", "-B", SCRIPT, "--project", self.cwd, *names],
                             cwd=self.root/"config", env=env, stdin=subprocess.DEVNULL,
                             timeout=75, capture_output=True)
        self.assertEqual(run.returncode, code, (run.stdout, run.stderr))
        self.assertEqual(run.stderr, b"")
        self.assertNotIn(b"PRIVATE", run.stdout)
        result = json.loads(run.stdout)
        self.assertIs(result["passed"], code == 0)
        self.assertEqual(result["scope"], "skills/list")
        for field in ("attachment_verified", "implicit_selection_verified", "execution_verified"):
            self.assertIs(result[field], False)
        return result

    def test_real_discovery(self):
        self.assertEqual(self.cli(0, NAME)["matched"], [NAME])

    def test_real_duplicate(self):
        other = self.cwd / ".agents/skills" / NAME / "SKILL.md"
        other.parent.mkdir(parents=True)
        other.write_bytes(self.path.read_bytes())
        self.assertEqual(self.cli(1, NAME)["issues"], [dict(name=NAME, reason="ambiguous")])

    def test_invalid_name_no_disclosure(self):
        result = self.cli(2, "../PRIVATE")
        self.assertEqual(result["error"], "invalid_names")
