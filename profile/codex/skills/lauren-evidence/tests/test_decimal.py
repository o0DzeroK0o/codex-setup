"""A loss of precision must not manufacture a matching receipt."""
import test_evidence as harness
import unittest


class DecimalInput(unittest.TestCase):
    def setUp(self):
        self.fixture = harness.EvidenceTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def compare(self, expected, observed, code):
        case = self.fixture
        case.write("plus.json", '{"exit":0,"fields":{"value":' + expected + '}}')
        source = """from pathlib import Path
import sys
Path("ran.txt").touch()
value = int(Path(sys.argv[1]).read_text())
if value:
    print('{"passed":true,"value":NUMBER}')
else:
    print('{"passed":false,"value":0}')
raise SystemExit(int(not value))
""".replace("NUMBER", observed)
        case.write("check.py", source)
        row = case.capture(code)
        self.assertEqual((case.root/"run.json").is_file(), not code)
        if code == 0:
            case.audit(row["pin"])

    def test_underflow_expectation(self):
        self.compare("1e-999","0.0",2)
        self.assertFalse((self.fixture.root/"ran.txt").exists())

    def test_lost_precision_expectation(self):
        self.compare("0.10000000000000001","0.1",2)

    def test_underflow_response(self):
        self.compare("0.0","1e-999",1)

    def test_rounded_response(self):
        self.compare("0.1","0.10000000000000001",1)

    def test_fractional_control(self):
        self.compare("0.10","0.1",0)

    def test_exponent_control(self):
        self.compare("12.50","1.25e1",0)
