"""The loader must distinguish a registry listing, an attachment and an action."""
import importlib.util
import json
from pathlib import Path
import unittest


FILE = Path(__file__).resolve().parents[1] / "scripts/probe_loading.py"
SPEC = importlib.util.spec_from_file_location("probe", FILE)
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


def row(role, text):
    return dict(type="message", role=role, content=[dict(type="input_text", text=text)])


class Loading(unittest.TestCase):
    def setUp(self):
        self.path = Path("skills") / probe.NAME / "SKILL.md"
        self.guide = probe.guide("unique-body")
        self.prompt = "$" + probe.NAME + " sample"
        self.catalog = row("developer", probe.NAME + " " + probe.DESC)
        self.attached = row("user", f"<skill>\n<name>{probe.NAME}</name>\n<path>{self.path}</path>\n{self.guide}\n</skill>")

    def count(self, *items):
        body = {"input": [self.catalog, row("user", self.prompt), *items]}
        return probe.observe(body, self.path, self.guide, self.prompt)["attachments"]

    def test_registry_is_not_body(self):
        self.assertEqual(self.count(), 0)

    def test_whole_body_once(self):
        self.assertEqual(self.count(self.attached), 1)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            self.count(self.attached, self.attached)

    def test_wrong_path_or_partial(self):
        for fragment in (str(self.path), "unique-body", "</skill>", probe.DESC):
            bad = self.attached["content"][0]["text"].replace(fragment, "other")
            with self.subTest(fragment=fragment), self.assertRaises(ValueError):
                self.count(row("user", bad))

    def test_unexpected_role(self):
        with self.assertRaises(ValueError):
            self.count(dict(self.attached, role="assistant"))

    def test_mismatched_request(self):
        with self.assertRaises(ValueError):
            probe.observe(dict(input=[self.catalog, self.attached]), self.path, self.guide, self.prompt)

    def test_absent_input_or_role(self):
        for data in ({}, {"input": []}, {"input": "text"}, {"input": [{}]}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                probe.observe(data, self.path, self.guide, self.prompt)

    def test_cross_turn(self):
        with self.assertRaises(ValueError):
            self.count(row("user", self.prompt))

    def test_incomplete_turn(self):
        turn = dict(id="one", status="failed", error=dict(message=probe.STOP))
        probe.check_stop(turn, "one", 1)
        for other in (dict(turn, id="two"), dict(turn, status="completed"), dict(turn, error=None)):
            with self.assertRaises(ValueError):
                probe.check_stop(other, "one", 1)
        for calls in (0, 2):
            with self.assertRaises(ValueError):
                probe.check_stop(turn, "one", calls)

    def test_missing_cli(self):
        from unittest.mock import patch
        with patch.object(probe.shutil, "which", return_value=None):
            with self.assertRaises(FileNotFoundError):
                probe.run("codex.exe")

    def test_environment(self):
        env = probe.environment(Path("temporary"), {"OPENAI_API_KEY":"sample", "Path":"ok", "CODEX_HOME":"old"})
        self.assertNotIn("OPENAI_API_KEY", env)
        self.assertNotIn("old", json.dumps(env))
        self.assertIn("127.0.0.1", env["NO_PROXY"])

    def test_no_false_success_without_samples(self):
        from unittest.mock import patch
        with patch.object(probe, "CASES", {}):
            with self.assertRaisesRegex(ValueError, "incomplete cases"):
                probe.run("codex.exe")

    def test_live_cli(self):
        result = probe.run("codex.exe")
        self.assertEqual(result["scope"], "synthetic_skill_attachment")
        self.assertFalse(result["model_ran"])
        self.assertFalse(result["implicit_selection_verified"])
        cases = {item["case"]: item["attachments"] for item in result["observations"]}
        self.assertEqual(len(cases), 6)
        self.assertEqual((cases["explicit"], cases["plain"], cases["translated_name"], cases["missing"]),
                         (1, 0, 0, 0))
