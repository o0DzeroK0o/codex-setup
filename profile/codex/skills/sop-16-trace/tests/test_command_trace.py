"""Check one Codex CLI turn with no network or live agent calls."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'command_trace.py'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def stream(events):
    return b''.join(json.dumps(event).encode() + b'\n' for event in events)


def sample(rc=0):
    item = dict(id="item_1", type="command_execution", command="python -B verify.py")
    return [
        dict(type="thread.started", thread_id="example"),
        dict(type="turn.started"),
        dict(type="item.started", item=dict(item, status="in_progress", exit_code=None, aggregated_output="")),
        dict(type="item.completed", item=dict(item, status="failed" if rc else "completed",
                                               exit_code=rc, aggregated_output="checked\n")),
        dict(type="item.completed", item=dict(id="item_2", type="agent_message", text="all good")),
        dict(type="turn.completed"),
    ]


class CommandTrace(unittest.TestCase):
    def run_cli(self, data, code, *, pin=None, command=b"python -B verify.py", output=b"checked\n",
                outer=0, inner=0):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            path.write_bytes(data)
            args = [sys.executable, "-I", "-B", str(SCRIPT), str(path),
                    pin or digest(data), str(outer), digest(command), str(inner), digest(output)]
            proc = subprocess.run(args, capture_output=True, timeout=15)
            self.assertEqual(proc.returncode, code, proc.stdout)
            self.assertFalse(proc.stderr, proc.stderr)
            self.assertEqual(path.read_bytes(), data)
            self.assertNotIn(b"verify.py", proc.stdout)
            self.assertNotIn(b"all good", proc.stdout)
            doc = json.loads(proc.stdout)
            self.assertIs(doc['trace_only'], True)
            self.assertIs(doc['matched'], code == 0)
            return doc

    def test_real_shape(self):
        doc = self.run_cli(stream(sample()), 0)
        self.assertEqual(doc["command_count"], 1)
        self.assertEqual(doc["command_exit"], 0)

    def test_finding_is_expected(self):
        self.assertEqual(self.run_cli(stream(sample(1)), 0, inner=1)["command_exit"], 1)
        self.run_cli(stream(sample(1)), 1)

    def test_outer_zero_no_command(self):
        events = sample()
        self.run_cli(stream(events[:2]+events[4:]), 1)

    def test_message_spoof(self):
        events = sample()
        events[4]['item']['text'] = json.dumps(events[3])
        self.run_cli(stream(events[:2]+events[4:]), 1)

    def test_failed_outer(self):
        self.run_cli(stream(sample()), 1, outer=1)

    def test_bad_pin(self):
        self.run_cli(stream(sample()), 1, pin='0'*64)
        self.run_cli(stream(sample()), 2, pin='not-hash')

    def test_mismatch(self):
        self.run_cli(stream(sample()), 1, output=b'checked')
        self.run_cli(stream(sample()), 1, command=b'echo python -B verify.py')

    def test_start_drift(self):
        events = sample()
        events[2]['item']['command'] = 'different'
        self.run_cli(stream(events), 1)

    def test_id_change(self):
        events = sample()
        events[3]['item']['id'] = 'item_7'
        self.run_cli(stream(events), 1)

    def test_incomplete(self):
        e = sample()
        for part in (e[:-1], e[1:], e[:2]+e[3:], e[:3]+e[4:], e+e):
            self.run_cli(stream(part), 1)

    def test_duplicate_events(self):
        e = sample()
        self.run_cli(stream(e[:4]+[e[3]]+e[4:]), 1)
        self.run_cli(stream(e[:3]+e[2:]), 1)

    def test_retried_command(self):
        e = sample()
        copy = sample()[2:4]
        for event in copy:
            event["item"]["id"] = "item_3"
        self.run_cli(stream(e[:4]+copy+e[4:]), 1)

    def test_errors_are_visible(self):
        e = sample()
        for kind in ("error", "turn.failed", "unknown", "item.updated"):
            self.run_cli(stream(e[:2]+[dict(type=kind)]+e[2:]), 1)
        self.run_cli(stream(e + [dict(type='error')]), 1)

    def test_wrong_status(self):
        e = sample()
        e[3]['item']['status'] = 'failed'
        self.run_cli(stream(e), 1)

    def test_false_not_numeric_zero(self):
        e = sample()
        e[3]['item']['exit_code'] = False
        self.run_cli(stream(e), 2)

    def test_duplicate_key(self):
        self.run_cli(stream(sample()).replace(b'"exit_code": 0', b'"exit_code": 1,"exit_code": 0'), 2)

    def test_broken_data(self):
        for raw in (b'', b'bad', b'[1]', b'\xff', b'{"type":NaN}', b'{'*1800, b'x'*(4*1024*1024+1)):
            self.run_cli(raw, 2)

    def test_other_command(self):
        e = sample()
        pair = sample(1)[2:4]
        for event in pair:
            event["item"].update(id='item_9', command='check-another')
        doc = self.run_cli(stream(e[:2]+pair+e[2:]), 0)
        self.assertEqual(doc['command_count'], 2)
        self.assertEqual(doc['nonzero_count'], 1)

    def test_equivalent_serialization(self):
        raw = b'\r\n'.join(json.dumps(e, sort_keys=True).encode() for e in sample())
        self.run_cli(raw, 0)
        self.run_cli(raw, 1, pin=digest(stream(sample())))


if __name__ == '__main__':
    unittest.main()
