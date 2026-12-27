import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
SCAFFOLD_CLI = SCRIPTS_DIR / "scaffold_verify_skill.py"
CHECK_GUIDES = SCRIPTS_DIR / "check_guides.py"


class ScaffoldVerifySkillTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_scaffold(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SCAFFOLD_CLI), *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_dry_run_writes_nothing(self):
        r = self.run_scaffold("--name", "verify-demo", "--output-dir", str(self.root), "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        data = json.loads(r.stdout)
        self.assertTrue(data["dry_run"])
        self.assertEqual(len(data["files"]), 3)
        self.assertFalse((self.root / "verify-demo").exists())

    def test_scaffold_passes_check_guides_and_doctor(self):
        r = self.run_scaffold(
            "--name", "verify-demo",
            "--output-dir", str(self.root),
            "--app-cmd", "npm run dev",
        )
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        skill_dir = self.root / "verify-demo"
        self.assertTrue((skill_dir / "SKILL.md").is_file())
        self.assertTrue((skill_dir / "scripts" / "verify.py").is_file())
        self.assertTrue((skill_dir / "references" / "flow-map.md").is_file())

        check = subprocess.run(
            [sys.executable, "-B", str(CHECK_GUIDES), "verify-demo/SKILL.md"],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(check.returncode, 0, check.stderr + check.stdout)
        report = json.loads(check.stdout)[0]
        self.assertEqual(report["errors"], [])

        doctor = subprocess.run(
            [sys.executable, "-B", str(skill_dir / "scripts" / "verify.py"), "doctor"],
            cwd=skill_dir,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(doctor.returncode, 0, doctor.stderr + doctor.stdout)
        payload = json.loads(doctor.stdout)
        self.assertEqual(payload["phase"], "doctor")
        self.assertTrue(payload["passed"])
        self.assertEqual(payload["app_cmd"], "npm run dev")

    def test_refuses_overwrite_without_force(self):
        r1 = self.run_scaffold("--name", "verify-app", "--output-dir", str(self.root))
        self.assertEqual(r1.returncode, 0, r1.stderr + r1.stdout)
        r2 = self.run_scaffold("--name", "verify-app", "--output-dir", str(self.root))
        self.assertEqual(r2.returncode, 2)
        self.assertIn("error:", r2.stderr)
        r3 = self.run_scaffold("--name", "verify-app", "--output-dir", str(self.root), "--force")
        self.assertEqual(r3.returncode, 0, r3.stderr + r3.stdout)

    def test_invalid_names_exit_2(self):
        for bad in ("../bad", "Bad_Name", "-leading-hyphen", ""):
            r = self.run_scaffold("--name", bad, "--output-dir", str(self.root))
            self.assertEqual(r.returncode, 2, f"expected exit 2 for {bad!r}")
            self.assertIn("error:", r.stderr)


if __name__ == "__main__":
    unittest.main()
