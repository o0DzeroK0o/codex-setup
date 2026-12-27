"""Drive pair.py with temporary reviewed Python fixtures."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HOME = Path(__file__).resolve().parents[1]
CLI = HOME / "scripts/pair.py"
PLAN = HOME / "assets/price-plan.json"
ADAPTER = """import json,runpy,sys
from pathlib import Path
data = json.load(sys.stdin)
Path("new").open("xb").close()
result = runpy.run_path(sys.argv[1])["price"](**data)
print(json.dumps({"value":result}))
"""
GOOD = "def price(list_price,discount): return list_price-discount"
BAD = GOOD + "-int(bool(discount))"


class Pair(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.plan = self.root / "plan.json"
        self.plan.write_bytes(PLAN.read_bytes())
        self.version("old", BAD)
        self.version("new", GOOD)
        self.version("driver", ADAPTER)

    def version(self, name, text):
        (self.root / (name + ".py")).write_text(text, encoding="utf8")

    def check(self, exit_code, pin=None):
        pin = pin or hashlib.sha256(self.plan.read_bytes()).hexdigest()
        p = subprocess.run([sys.executable, "-I", "-B", str(CLI), "plan.json", "--pin", pin,
                            "--driver", "driver.py", "--before", "old.py", "--after", "new.py"],
                           cwd=self.root, capture_output=True, timeout=20, stdin=subprocess.DEVNULL)
        self.assertEqual(p.returncode, exit_code, (p.stdout[:200], p.stderr[:200]))
        self.assertFalse(p.stderr)
        row = json.loads(p.stdout)
        self.assertIs(row["passed"], exit_code == 0)
        self.assertNotIn(b"PRIVATE_DATA", p.stdout)
        return row

    def test_repaired_and_same_control(self):
        row = self.check(0)
        self.assertEqual(row["targets"], ["price"])
        self.assertEqual(row["controls"], ["no_discount"])
        self.assertEqual(len(row["runs"]), 4)
        self.assertFalse((self.root / "new").exists())

    def test_baseline_already_right(self):
        self.version("old", GOOD + " + 0")
        row = self.check(1)
        self.assertEqual((row["stage"],row["case"]), ("before","price"))

    def test_regressed_control(self):
        self.version("new", GOOD + "+int(discount==0)")
        row = self.check(1)
        self.assertEqual((row["stage"],row["case"]), ("after","no_discount"))

    def test_wrong_fix(self):
        self.version("new", GOOD + "+int(bool(discount))")
        self.assertEqual(self.check(1)["case"], "price")

    def test_setup_error_is_not_a_reproduction(self):
        self.version("old", "raise RuntimeError('PRIVATE_DATA')")
        self.assertEqual(self.check(2)["error"], "driver_error")

    def test_missing_control_and_duplicate(self):
        rows = json.loads(PLAN.read_bytes())["cases"]
        for cases in ([rows[0]], [rows[1]], rows + [rows[0]],
                      rows + [dict(rows[0],id="mirror")]):
            self.plan.write_text(json.dumps(dict(cases=cases)))
            self.check(2)

    def test_ambiguous_json(self):
        for plan in ('{"cases":[],"cases":[]}', '{"cases":[NaN]}', '{"cases":[1e999]}'):
            self.plan.write_text(plan)
            self.check(2)

    def test_types(self):
        rows = json.loads(PLAN.read_bytes())["cases"]
        rows[0]["after"]["value"] = True
        self.plan.write_text(json.dumps(dict(cases=rows)))
        self.version("new", "def price(**data): return 1")
        self.assertEqual(self.check(1)["stage"], "after")

    def test_bad_pin_before_execution(self):
        self.version("driver", "from pathlib import Path\nPath(__file__).with_suffix('.ran').touch()")
        self.check(2, pin="0"*64)
        self.assertFalse((self.root/"driver.ran").exists())

    def test_no_commands_in_plan(self):
        data = json.loads(PLAN.read_bytes())
        data["command"] = "nothing"
        self.plan.write_text(json.dumps(data))
        self.check(2)

    def test_drift(self):
        self.version("driver", ADAPTER + "\nPath(sys.argv[1]).write_text('changed')")
        self.assertEqual(self.check(2)["error"], "changed")

    def test_unexpected_output(self):
        for extra in ('print("PRIVATE_DATA")', 'print("PRIVATE_DATA",file=sys.stderr)'):
            self.version("driver", ADAPTER + "\n" + extra)
            self.check(2)

    def test_same_program(self):
        self.version("old", GOOD)
        self.check(2)

    def test_underflow(self):
        self.plan.write_text(self.plan.read_text().replace('"value": 42', '"value": 1e-999'))
        self.version("new", "def price(list_price,discount): return 0.0 if discount else list_price")
        self.assertEqual(self.check(2)["error"], "precision")

    def test_colliding_decimals(self):
        self.plan.write_text(self.plan.read_text().replace('"value": 42', '"value": 0.10000000000000001'))
        self.version("new", "def price(list_price,discount): return 0.1 if discount else list_price")
        self.assertEqual(self.check(2)["error"], "precision")

    def test_ordinary_decimals(self):
        self.plan.write_text(self.plan.read_text().replace('"value": 42', '"value": 0.10'))
        self.version("new", "def price(list_price,discount): return 0.1 if discount else list_price")
        self.check(0)
