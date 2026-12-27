"""Check only rendered Skill rows, never infer selection from user text or tool specs."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1]/"scripts/check_registry.py"
REG = runpy.run_path(str(SCRIPT))
NAME = "demo-school"
INFO = "- demo-school: (file: r0/demo-school/SKILL.md)"


def message(text, role="developer"):
    return dict(type="message",role=role,content=[dict(type="input_text",text=text)])


class Preview(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.skills = Path(temp.name).resolve()/"skill folder"
        self.roots = "- `r0` = `"+self.skills.as_posix()+"`"

    def body(self, listing=INFO, roots=None):
        return "\n".join(["<skills_instructions>", "## Skills", "Local fixtures",
                          "### Skill roots", self.roots if roots is None else roots,
                          "### Available skills", listing, "</skills_instructions>"])

    def check(self, *items):
        return REG["catalog"](list(items), self.skills, [NAME])

    def test_no_description(self):
        result = self.check(message(self.body()))
        self.assertEqual(result,dict(matched=[NAME],issues=[],described=[]))

    def test_text_present(self):
        row = INFO.replace(": ",": PRIVATE words ",1)
        result = self.check(message(self.body(row)))
        self.assertEqual(result["described"],[NAME])
        self.assertEqual(result["matched"],[NAME])
        self.assertNotIn("PRIVATE",json.dumps(result))

    def test_alias_and_crlf(self):
        text = self.body().replace("r0","r15").replace("\n","\r\n")
        self.assertEqual(self.check(message(text))["matched"],[NAME])

    def test_nonmatching_prefix(self):
        row = INFO.replace(NAME,NAME+"-extra")
        result = self.check(message(self.body(row)),message(self.body(),"user"))
        self.assertEqual(result["matched"],[])
        self.assertEqual(result["issues"],[dict(name=NAME,reason="missing")])

    def test_wrong_root(self):
        text = self.body(roots=self.roots.replace("skill folder","other"))
        self.assertEqual(self.check(message(text))["issues"],[dict(name=NAME,reason="wrong_path")])

    def test_same_name_twice(self):
        double = self.body(INFO+"\n"+INFO)
        self.assertEqual(self.check(message(double))["issues"],[dict(name=NAME,reason="ambiguous")])

    def test_other_roles_ignored(self):
        for role in ("user","assistant","tool"):
            with self.subTest(role=role), self.assertRaises(ValueError):
                self.check(message(self.body(),role))

    def test_mentions_ignored(self):
        with self.assertRaises(ValueError):
            self.check(message("Quoted instructions\n"+self.body()))

    def test_additional_tools_ignored(self):
        item = dict(message(self.body()),type="additional_tools")
        with self.assertRaises(ValueError):
            self.check(item)

    def test_two_sections(self):
        with self.assertRaises(ValueError):
            self.check(message(self.body()), message(self.body()))

    def test_damaged_section(self):
        for invalid in ("</skills_instructions>","### Skill roots","### Available skills"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.check(message(self.body().replace(invalid,"")))

    def test_unrecognized_row(self):
        with self.assertRaises(ValueError):
            self.check(message(self.body(INFO+"\n- demo-school: no file")))

    def test_missing_alias(self):
        with self.assertRaises(ValueError):
            self.check(message(self.body(INFO.replace("r0","r17"))))

    def test_alias_repeated(self):
        with self.assertRaises(ValueError):
            self.check(message(self.body(roots=self.roots+"\n"+self.roots)))

    def test_relative_root(self):
        with self.assertRaises(ValueError):
            self.check(message(self.body(roots="- `r0` = `relative`")))

    def test_escape(self):
        for fragment in ("../demo-school", "dir/../demo-school", "/demo-school","d:/demo-school","a\\demo-school"):
            with self.subTest(fragment=fragment), self.assertRaises(ValueError):
                self.check(message(self.body(INFO.replace("r0/demo-school","r0/"+fragment))))

    def test_plugin_prefix(self):
        listing = "- other:demo-school: unrelated (file: r0/pkg/demo-school/SKILL.md)"
        result = self.check(message(self.body(listing)))
        self.assertEqual(result["issues"],[dict(name=NAME,reason="missing")])

    def test_do_not_count_description_as_row(self):
        listing = "- more: "+INFO+" example (file: r0/more/SKILL.md)"
        with self.assertRaises(ValueError):
            self.check(message(self.body(listing)))

    def test_other_guide_text(self):
        extra = message("Use ### Available skills and read SKILL.md for "+NAME)
        result = self.check(extra, message(self.body()))
        self.assertEqual(result["matched"], [NAME])
