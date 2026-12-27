"""The runtime tests intentionally exercise the installed weights and CLI."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
DEMO = json.loads((HERE / "assets/demo.json").read_bytes())


class Decisions(unittest.TestCase):
    def call(self, data, expected):
        raw = json.dumps(data, ensure_ascii=False) if isinstance(data, dict) else data
        proc = subprocess.run([sys.executable, "-I", "-B", str(HERE / "scripts/decide.py"), "-"],
                              input=raw.encode(), capture_output=True, timeout=150)
        self.assertEqual(proc.returncode, expected, proc.stderr[:300])
        self.assertNotIn(b"SECRET", proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def test_cpu_batch_and_truncation(self):
        result = self.call(dict(DEMO, texts=DEMO["texts"] + ["word " * 1200]), 0)
        self.assertEqual(result["device"], "cpu")
        rows = result["results"]
        self.assertEqual(len(rows), 4)
        self.assertEqual([r["label"] for r in rows[:2]], ["bug", "feature"])
        self.assertTrue(all(r["decision"] == "review" for r in rows))
        self.assertEqual(rows[3]["reason"], "truncated")
        self.assertIsNone(rows[3]["label"])
        self.assertAlmostEqual(sum(rows[0]["scores"].values()), 1, places=3)

    def test_bad_requests(self):
        bad = ["", "{", '{"a":1,"a":2}', dict(DEMO, threshold=True), dict(DEMO, threshold=1.1),
               dict(DEMO, threshold=float("nan")), dict(DEMO, labels={"only":"X"}),
               dict(DEMO, labels={"x":"X", "X":"Y"}), dict(DEMO, texts=["  "]),
               dict(DEMO, texts=["SECRET" * 3000]), dict(DEMO, run="SECRET")]
        for case in bad:
            with self.subTest(index=bad.index(case)):
                self.assertEqual(self.call(case, 2)["status"], "invalid_input")

    def test_decision_gate(self):
        from decide import gate
        self.assertEqual(gate({"a":.9,"b":.1}, .9)["decision"], "suggest")
        self.assertEqual(gate({"a":.9,"b":.1}, .91)["decision"], "review")
        self.assertEqual(gate({"a":.5,"b":.5}, .4)["decision"], "review")
        self.assertEqual(gate({"a":.95,"b":.05}, None)["decision"], "review")
        self.assertEqual(gate({"other":.99,"b":.01}, .8)["decision"], "review")
        for scores in ({"a":None,"b":.2}, {"a":1,"b":.2}, {"a":float("nan"),"b":0}):
            with self.assertRaises(ValueError):
                gate(scores, .9)

    def test_no_model(self):
        from decide import load_model
        with self.assertRaises(FileNotFoundError):
            load_model(HERE / "missing-model")

    def test_stream_reuse(self):
        data = [dict(DEMO, threshold=.9), {"wrong":"SECRET"}, dict(DEMO, threshold=.99)]
        raw = "".join(json.dumps(d)+"\n" for d in data)
        p = subprocess.run([sys.executable, "-I", "-B", str(HERE / "scripts/decide.py"), "--stream", "-"],
                           input=raw.encode(), capture_output=True, timeout=150)
        self.assertEqual(p.returncode, 2)
        self.assertNotIn(b"SECRET", p.stdout + p.stderr)
        rows = [json.loads(line) for line in p.stdout.splitlines()]
        self.assertEqual([r["status"] for r in rows], ["ok", "invalid_input", "ok"])
        self.assertGreater(rows[0]["load_ms"], 0)
        self.assertEqual(rows[2]["load_ms"], 0)
        self.assertEqual(rows[0]["results"][0]["decision"], "suggest")
        self.assertEqual(rows[2]["results"][0]["decision"], "review")

    def test_pinned_tokenizer(self):
        import hashlib
        from model_files import MODEL, META, TOKEN_CONFIG, normalize
        # The source has no final newline. The text fixture includes the editor's newline.
        raw = (HERE / "assets/original-tokenizer.txt").read_bytes().replace(b"\r\n", b"\n").removesuffix(b"\n")
        self.assertEqual(normalize(raw), (MODEL / TOKEN_CONFIG).read_bytes())
        self.assertEqual(hashlib.sha256(normalize(raw)).hexdigest(), META["sha256"][TOKEN_CONFIG])
        with self.assertRaises(ValueError):
            normalize(raw + b" ")


if __name__ == "__main__":
    unittest.main()
