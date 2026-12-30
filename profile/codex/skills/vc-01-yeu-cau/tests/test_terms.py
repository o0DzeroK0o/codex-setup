"""Offline acceptance cases for the lookup CLI."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "scripts" / "terms.py"
REFERENCE = ROOT / "references" / "tu-khoa.md"
TERMS = """shift left
empirical
restate in your own words
implicit invariants
implicit state machines
lint rule
deterministic checks
formal verification
property based testing
fuzzing
gardening
swarm it
maximum entropy
effort max
megacook
make no mistakes
favor the shooter
bullet magnetism
hit confirmation
sound occlusion
audio prioritization
silhouette readability
air strafing
momentum preservation
input buffering
the 40 second rule
visual weenies
sightlines
weight transfer
drift forgiveness
active ragdolls
systemic interactions
diegetic ui
audio ducking
loot gradient
variable ratio rewards
pity timer
economy sink
encumbrance
rubber banding
oneshot protection
ai director
invisible tutorial""".splitlines()
EXPECTED = """25 · input buffering · Đệm phím
Thử — Bấm nhảy ngay trước khi chạm đất trong cửa sổ đã chốt. Kiểm tra chỉ nhảy một lần ở khung hình hợp lệ đầu tiên.
Đối chứng — Bấm quá sớm thì lệnh hết hạn. Giữ nguyên tốc độ và thời gian còn được nhảy sau khi rời mép.
"""


class Checks(unittest.TestCase):
    def cli(self, *queries, tool=TOOL):
        return subprocess.run([sys.executable, "-I", "-B", str(tool), *queries],
                              capture_output=True, encoding="utf8", timeout=15)

    def test_complete_catalog(self):
        result = self.cli(*TERMS)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 129)
        for number, term in enumerate(TERMS, 1):
            start = 3 * (number - 1)
            self.assertTrue(lines[start].startswith(f"{number} · {term} · "))
            self.assertTrue(lines[start+1].startswith("Thử — "))
            self.assertTrue(lines[start+2].startswith("Đối chứng — "))

    def test_exact_lookup(self):
        result = self.cli("input buffering", "25")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, EXPECTED, ""))

    def test_normalized_vietnamese(self):
        decomposed = unicodedata.normalize("NFD", "  ĐỆM  PHÍM ")
        self.assertEqual(self.cli(decomposed).stdout, EXPECTED)

    def test_hyphen_and_order(self):
        data = self.cli("input-buffering", "PROPERTY‑BASED TESTING", "25")
        self.assertTrue(data.stdout.startswith(EXPECTED + "9 · property based testing · "))
        self.assertEqual(len(data.stdout.splitlines()), 6)

    def test_unknown_is_atomic(self):
        for text in ("dịch từ input buffering", "input", "44", " ", "megacook!"):
            result = self.cli("25", text)
            self.assertEqual((result.returncode, result.stdout), (1, ""))
            self.assertIn("đối số 2", result.stderr)

    def test_negative_number(self):
        result = self.cli("-25")
        self.assertEqual((result.returncode, result.stdout), (1, ""))

    def damaged(self, content):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            script = folder / "scripts" / TOOL.name
            script.parent.mkdir()
            shutil.copyfile(TOOL, script)
            if content is not None:
                (folder / "references").mkdir()
                (folder / "references" / REFERENCE.name).write_text(content, encoding="utf8")
            result = self.cli("25", tool=script)
            self.assertEqual((result.returncode, result.stdout), (2, ""))
            self.assertIn("43 mục", result.stderr)

    def test_missing_and_truncated_table(self):
        self.damaged(None)
        self.damaged(REFERENCE.read_text(encoding="utf8").split("| 43 |")[0])

    def test_duplicate_label(self):
        self.damaged(REFERENCE.read_text(encoding="utf8").replace("| Đệm phím |", "| empirical |"))


if __name__ == "__main__":
    unittest.main()
