"""Exercise the public channel-memory CLI in disposable production directories."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "scripts" / "film_memory.py"


class FilmMemoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name)
        self.root = self.project / "channels"
        self.channel = self.root / "test-channel"

    def call(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, str(CLI), *map(str, args)], cwd=self.project,
            capture_output=True, text=True, timeout=15,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def channel_call(self, command, *args, **kwargs):
        return self.call(command, self.root, "test-channel", *args, **kwargs)

    def test_help_names_arguments(self):
        for command, argument in [("snapshot", "OUTPUT_JSON"), ("record", "LESSON_JSON"),
                                  ("promote", "LESSON_ID"), ("init", "--name")]:
            with self.subTest(command=command):
                help_text = self.call(command, "--help").stdout
                self.assertIn(argument, help_text)
                self.assertIn("CHANNEL", help_text)
                self.assertIn("ROOT", help_text)

    def test_existing_channel_and_snapshot_are_preserved(self):
        self.channel_call("init", "--name", "First")
        self.channel_call("init", "--name", "Second", success=False)
        self.channel_call("validate")
        output = self.project / "snapshot.json"
        self.channel_call("snapshot", output)
        original = output.read_bytes()
        self.assertEqual(json.loads(original)["channel"]["name"], "First")
        self.channel_call("snapshot", output, success=False)
        self.assertEqual(output.read_bytes(), original)
        self.channel_call("snapshot", self.channel / "other.json", success=False)
        self.assertFalse((self.channel / "other.json").exists())

    def test_promotion_and_baseline_filter(self):
        self.channel_call("init", "--name", "Channel")
        benchmarks = json.loads((self.channel / "benchmarks.json").read_bytes())
        benchmarks.append({"id": "poster", "criterion": "caption legible", "outputs": ["thumbnail"]})
        (self.channel / "benchmarks.json").write_text(json.dumps(benchmarks), encoding="utf-8")
        results = {row["id"]: "pass" for row in benchmarks if row["id"] != "poster"}
        item = dict(id="handoff", channel_id="test-channel", domain="prop", outputs=["video"],
                    finding="Contact drift", change="Adjust pivot", rule="Bind hand",
                    applies_when="At handoff", not_for="Static shot")
        item["evidence"] = [{"role": r, "path": r + ".txt"} for r in ("before", "after", "review")]
        (self.channel / "before.txt").write_bytes(b"old frame")
        (self.channel / "after.txt").write_bytes(b"new frame")
        review_path = self.channel / "review.txt"
        review = dict(decision="accept", reviewer="fixture", identity_changed=False, results=results)
        review_path.write_text(json.dumps(review), encoding="utf-8")
        proposal = self.project / "lesson.json"
        proposal.write_text(json.dumps(item), encoding="utf-8")
        self.channel_call("record", proposal)
        def snapshot(name):
            path = self.project / name
            self.channel_call("snapshot", path)
            return json.loads(path.read_bytes())["lessons"]
        self.assertEqual(snapshot("candidate.json"), [])
        original_review = review_path.read_bytes()
        review_path.write_text("changed evidence", encoding="utf-8")
        failed = self.channel_call("promote", "handoff", success=False)
        self.assertIn("Evidence changed", failed.stderr)
        review_path.write_bytes(original_review)
        self.channel_call("promote", "handoff")
        self.assertEqual([x["id"] for x in snapshot("accepted.json")], ["handoff"])
        (self.channel / "STYLE.md").write_text("revised baseline", encoding="utf-8")
        self.assertEqual(snapshot("new-baseline.json"), [])


if __name__ == "__main__":
    unittest.main()
