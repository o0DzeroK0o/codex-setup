"""Offline regression tests using disposable local routing fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "scripts/check_routes.py"


class RouteChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.main = self.root / "AGENTS.md"
        self.rule = "- Review → " + chr(96) + "vc-01-review" + chr(96) + ".\n"
        self.content = "Use " + chr(96) + "lauren-verify" + chr(96) + ".\n" + self.rule
        for name in ["lauren-verify", "vc-01-review"]:
            folder = self.root / "skills" / name
            (folder / "agents").mkdir(parents=True)
            (folder / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: Review changes\n---\nReview.\n", encoding="utf8")

    def check(self, content, code, *options):
        self.main.write_text(content, encoding="utf8")
        r = subprocess.run([sys.executable, "-B", str(TOOL), *options], cwd=self.root,
                           capture_output=True, timeout=10)
        self.assertEqual(r.returncode, code, r.stderr + r.stdout)
        return json.loads(r.stdout)

    def test_default_or_true_allowed(self):
        self.assertTrue(self.check(self.content, 0)["passed"])
        self.policy("true")
        self.assertEqual(self.check(self.content, 0)["routes"], 1)

    def policy(self, value):
        p = self.root / "skills/vc-01-review/agents/openai.yaml"
        p.write_text("policy:\n  allow_implicit_invocation: " + value + "\n", encoding="utf8")

    def test_disabled_or_ambiguous(self):
        for value in ["false", "maybe", "true\n  allow_implicit_invocation: false"]:
            self.policy(value)
            self.assertIn("vc-01-review", self.check(self.content, 1)["policy_review"])

    def test_examples_and_comments_do_not_register_routes(self):
        for start, end in [("```md", "```"), ("~~~", "~~~"), ("<!--", "-->")]:
            hidden = start + "\n" + self.rule + end + "\n"
            with self.subTest(start=start):
                self.assertEqual(self.check(self.content + hidden, 0)["routes"], 1)
                self.assertEqual(self.check(self.content.replace(self.rule, hidden), 1)["missing_routes"],
                                 ["vc-01-review"])
        self.assertTrue(self.check(self.content.rstrip() + " <!-- note -->\n", 0)["passed"])
        self.assertTrue(self.check(self.rule + "<!-- `lauren-verify` -->\n", 1)["missing_lauren"])
        self.assertTrue(self.check(self.content + "~~~\n", 1)["unclosed_markup"])

    def test_personal_inventory_detects_missing_pair(self):
        section = "## Tự động dùng Skill VC\n"
        content = self.content.replace(self.rule, section + self.rule)
        data = self.check(content, 1, "--full")
        self.assertEqual(len(data["missing_slots"]), 47)
        self.assertIn("vc-02", data["missing_slots"])
        self.assertIn("sop-16", data["missing_slots"])
        self.assertNotIn("vc-01", data["missing_slots"])
        for group, n in [("vc", 32), ("sop", 16)]:
            if group == "sop":
                content += "## Tự động dùng Skill SOP\n"
            for number in range(2 if group == "vc" else 1, n+1):
                name = f"{group}-{number:02d}-fixture"
                folder = self.root / "skills" / name
                folder.mkdir()
                (folder / "SKILL.md").write_text(f"---\nname: {name}\n---\n", encoding="utf8")
                content += f"- Check {number} → `{name}`.\n"
        self.assertTrue(self.check(content, 0, "--full")["passed"])
        same = content.replace("- Check 2 → `vc-", "- ReVieW  → `vc-")
        self.assertEqual(self.check(same, 1, "--full")["duplicate_triggers"], [[3, 4]])
        swapped = content.replace(section, "## Tự động dùng Skill SOP\n")
        self.assertIn(3, self.check(swapped, 1, "--full")["misplaced_routes"])
        data = self.check(content + "- More → `sop-02-other`.\n", 1, "--full")
        self.assertEqual(data["duplicate_slots"], ["sop-02"])
        self.assertIn("sop-20", self.check(content + "- Extra → `sop-20-extra`.\n", 1, "--full")["extra_slots"])

    def test_mention_does_not_replace_a_route(self):
        text = self.content.replace("→", "see")
        self.assertEqual(self.check(text, 1)["missing_routes"], ["vc-01-review"])

    def test_duplicate(self):
        data = self.check(self.content+self.rule, 1)
        self.assertEqual(data["duplicates"], ["vc-01-review"])

    def test_unknown_target(self):
        data = self.check(self.content + self.rule.replace("vc-01-review", "sop-05-missing"), 1)
        self.assertEqual(data["unknown_targets"], ["sop-05-missing"])
