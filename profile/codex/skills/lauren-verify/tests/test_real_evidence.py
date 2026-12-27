"""Run public CLIs against offline fixtures. No repository or app required."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def call(self, script, *args):
        return subprocess.run([sys.executable, "-B", str(script), *args], cwd=self.root,
                              capture_output=True, text=True, encoding="utf8", timeout=12)

    def generate(self, hint="missing-binary-for-test-418"):
        r = self.call(SCRIPTS/"scaffold_verify_skill.py", "--name", "verify-app",
                      "--output-dir", ".", "--app-cmd", hint)
        self.assertEqual(r.returncode, 0, r.stderr)
        return self.root/"verify-app/scripts/verify.py"

    def check(self, result, code):
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertIs(payload["passed"], code == 0)
        return payload

    def test_suite_requires_real_success_by_id(self):
        src = self.root / "test_order.py"
        args = [SCRIPTS/"verify_suite.py", ".", "--count", "1", "--require", "test_order.Order.test_total"]
        for method, status in [
            ("def test_total(self): pass", 0),
            ("def test_replacement(self): pass", 1),
            ("def test_total(self): self.fail()", 1),
            ("@unittest.skip('skip')\n    def test_total(self): self.fail()", 1),
            ("@unittest.expectedFailure\n    def test_total(self): self.fail()", 1),
            ("def test_total(self): print('output')", 0),
            ("def test_total(self): pass\n    def test_extra(self): pass", 1),
        ]:
            with self.subTest(method=method):
                src.write_text("import unittest\nclass Order(unittest.TestCase):\n    " + method, encoding="utf8")
                data = self.check(self.call(*args), status)
                self.assertEqual(data["scope"], "unittest")
                if status == 0:
                    self.assertEqual(data["successful_ids"], ["test_order.Order.test_total"])
        self.assertEqual(self.check(self.call(*args, "--pattern", "absent*"), 1)["ran"], 0)

    def test_suite_duplicate_and_early_exit(self):
        src = self.root / "test_order.py"
        args = [SCRIPTS/"verify_suite.py", ".", "--count", "2", "--require", "test_order.Order.test_total"]
        src.write_text("import unittest\nclass Order(unittest.TestCase):\n    def test_total(self): pass\n"
                       "def load_tests(loader, suite, pattern):\n"
                       "    return unittest.TestSuite([Order('test_total'), Order('test_total')])\n", encoding="utf8")
        self.assertEqual(self.check(self.call(*args), 1)["duplicates"], [args[-1]])
        src.write_text("raise SystemExit(0)", encoding="utf8")
        self.assertEqual(self.check(self.call(*args), 1)["errors"], 1)
        src.write_text("import os\nos._exit(0)", encoding="utf8")
        self.check(self.call(*args), 2)
        self.assertEqual(self.call(*args, "--require", args[-1]).returncode, 2)

    def test_missing_executable(self):
        self.check(self.call(self.generate(), "doctor"), 2)

    def test_no_stub_success(self):
        self.check(self.call(self.generate("python"), "run"), 2)

    def test_hint_is_never_executed(self):
        hint = "python -c \"open('unexpected','w').close()\""
        app = self.generate(hint)
        self.check(self.call(app, "doctor"), 0)
        self.assertFalse((self.root/"unexpected").exists())
        status = self.check(self.call(app, "cleanup"), 0)
        self.assertEqual(status["cleaned"], [])
        self.assertFalse(status["behavior_verified"])

    def test_real_flow_and_negative_controls(self):
        app = self.generate("python")
        args = ["run", "--stdout-line", "ready", "--", sys.executable, "-B", "-c"]
        data = self.check(self.call(app, *args, "print('ready')"), 0)
        self.assertEqual(data["actual_exit"], 0)
        self.assertTrue(data["checks"][0]["found"])
        self.assertTrue(data["behavior_verified"])
        for code in ["print('not ready')", "print('ready'); raise SystemExit(4)",
                     "import sys; print('ready',file=sys.stderr)"]:
            self.check(self.call(app, *args, code), 1)

    def test_expectation_required_before_execution(self):
        app = self.generate()
        r = self.call(app, "run", "--", sys.executable, "-c", "open('unexpected','w').close()")
        self.check(r, 2)
        self.assertFalse((self.root/"unexpected").exists())

    def test_timeout(self):
        app = self.generate("python")
        self.check(self.call(app, "run", "--timeout", "1", "--stdout-line", "OK",
                             "--", sys.executable, "-c", "import time; time.sleep(4)"), 2)

    def diff(self, patch, code=0, *options):
        (self.root/"patch.diff").write_text(patch, encoding="utf8")
        r = self.call(SCRIPTS/"deslop_diff.py", "--diff-file", "patch.diff", *options)
        self.assertEqual(r.returncode, code, r.stderr+r.stdout)
        if code != 2:
            return json.loads(r.stdout)

    def test_review_equal_count_and_adjacent_comment(self):
        change = "--- a/test_a.py\n+++ b/test_a.py\n@@ -6,2 +6,2 @@\n # exactly one\n-assert n == 1\n+assert n >= 0\n"
        data = self.diff(change, 1, "--review")
        self.assertEqual(data["counts"], {"adjacent_comment": 1, "changed_assertion": 1})
        self.assertEqual({(f["side"], f["line"]) for f in data["findings"]}, {("new", 6), ("old", 7)})
        self.assertFalse(data["scope"]["checks_behavior"])
        self.diff(change.replace("# exactly one", "# noqa").replace("assert n", "value = n"), 0, "--review")

    def test_review_test_case_removal_and_skip(self):
        for name, declaration in [("test_a.py", "def test_one():"), ("a.spec.ts", "it('one', fn)")]:
            patch = f"--- a/{name}\n+++ b/{name}\n@@ -2 +1,0 @@\n-{declaration}\n"
            self.assertEqual(self.diff(patch, 1, "--review")["counts"], {"removed_test": 1})
        for name, skip in [("test_x.py", "@pytest.mark.skip"), ("x.test.ts", "test.skip('x', f);")]:
            patch = f"--- a/{name}\n+++ b/{name}\n@@ -0,0 +1 @@\n+{skip}\n"
            self.assertEqual(self.diff(patch, 1, "--review")["counts"], {"test_selection": 1})
        delete = "--- a/tests/helper.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-setup()\n"
        self.assertEqual(self.diff(delete, 1, "--review")["counts"], {"deleted_test_file": 1})
        self.diff("--- a/app.py\n+++ b/app.py\n@@ -1 +1 @@\n-x = 1\n+x = 2\n", 0, "--review")

    def test_review_unchanged_assertion_with_edited_condition(self):
        for opening in ("assert (", "self.assertEqual("):
            patch = ("--- a/test_math.py\n+++ b/test_math.py\n@@ -1,4 +1,4 @@\n"
                     f" def test_total():\n     {opening}\n-        n == 1\n+        n >= 0\n     )\n")
            with self.subTest(opening=opening):
                result = self.diff(patch, 1, "--review")
                self.assertEqual(result["counts"], {"test_context": 1})
                self.assertEqual(result["findings"][0]["line"], 3)
        control = ("--- a/test_math.py\n+++ b/test_math.py\n@@ -1,2 +1,2 @@\n"
                   "-    x = 5\n+    x = 5\n     assert x == 5\n")
        self.diff(control, 0, "--review")
        result = self.diff(control.replace("+    x = 5", "+    x = 7"), 1, "--review")
        self.assertEqual(result["counts"], {"test_context": 1})

    def test_floor_division_and_raised_error(self):
        self.diff("--- a/a.py\n+++ b/a.py\n@@ -0,0 +1,4 @@\n"
                  "+size = n // 2\n+except Exception:\n+    raise\n+foo = '# no comment'\n")

    def test_inline_comment_on_python(self):
        info = self.diff("--- a/a.py\n+++ b/a.py\n@@ -0,0 +3 @@\n+value = 5  # old limit\n", 1)
        self.assertEqual(info["counts"], {"added_comment": 1})

    def test_only_changed_lines(self):
        info = self.diff("--- a/a.ts\n+++ b/a.ts\n@@ -10,2 +10,3 @@\n"
                         " // old\n+++counter;\n x();\n@@ -30 +31 @@\n-y();\n+z();\n")
        self.assertEqual(info["scope"]["added_lines"], 2)

    def test_increment_and_file_boundary(self):
        info = self.diff("--- a/a.ts\n+++ b/a.ts\n@@ -0,0 +7,2 @@\n+++ n;\n+let x: any;\n", 1)
        self.assertEqual((info["findings"][0]["file"], info["findings"][0]["line"]), ("a.ts", 8))

    def test_pass_in_handler(self):
        info = self.diff("--- a/a.py\n+++ b/a.py\n@@ -0,0 +1,2 @@\n+except ValueError:\n+    pass\n", 1)
        self.assertEqual(info["counts"]["swallowed_exception"], 1)

    def test_malformed_or_unreadable_diff(self):
        for s in ("", "not a diff\n", "--- a/x.py\n+++ b/x.py\n@@ -0,0 +1,2 @@\n+x=1\n",
                  "--- a/x\n+++ b/../outside\n@@ -0,0 +1 @@\n+value\n"):
            with self.subTest(patch=s):
                self.diff(s, 2)

    def test_empty_git_result_is_distinct(self):
        info = self.diff("--- a/old.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-# old\n")
        self.assertEqual(info["scope"]["added_lines"], 0)

    def test_documentation_is_not_code(self):
        self.diff("--- a/guide.md\n+++ b/guide.md\n@@ -0,0 +1,2 @@\n+except:\n+catch {}\n")

    def test_removed_test_is_not_a_pass(self):
        info = self.diff("--- a/test_app.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-assert paid == 0\n", 1)
        self.assertEqual(info["counts"], {"removed_assertion": 1})

    def test_separate_changed_assertion_from_deletion(self):
        info = self.diff("--- a/test_a.py\n+++ b/test_a.py\n@@ -1 +1 @@\n-assert n == 1\n+assert n == 2\n")
        self.assertEqual(info["scope"]["changed_assertion_hunks"], 1)


    def test_weaker_equal_count_needs_review(self):
        info = self.diff("--- a/test_a.py\n+++ b/test_a.py\n@@ -7 +7 @@\n"
                         "-assert n == 1\n+assert n >= 0\n")
        self.assertEqual(info["scope"]["assertion_review"],
                         [{"file": "test_a.py", "old_lines": [7], "replacements": 1}])
        self.assertFalse(info["scope"]["checks_behavior"])

    def test_deleted_file_scope(self):
        info = self.diff("--- a/old.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-x=1\n")
        self.assertEqual(info["scope"]["deleted_files"], ["old.py"])

    def test_incomplete_second_file_or_no_edits(self):
        patch = "--- a/a.py\n+++ b/a.py\n@@ -0,0 +1 @@\n+x=1\n"
        for p in [patch + "--- a/b.py\n+++ b/b.py\n",
                  "--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n x=1\n",
                  "--- a/a.py\n+++ b/a.py\n@@ -0,0 +0,0 @@\n",
                  "--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-x=1\n+x=2\n+extra\n"]:
            with self.subTest(patch=p):
                self.diff(p, 2)

    def test_empty_git_is_no_evidence(self):
        import importlib.util
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location("diff_check", SCRIPTS/"deslop_diff.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        with patch.object(sys, "argv", ["diff_check"]), patch.object(tool, "run_git_diff", return_value=""), \
             patch("sys.stderr") as errors, patch("sys.stdout"):
            self.assertEqual(tool.main(), 2)
            self.assertIn("no text", str(errors.write.call_args_list))

    def test_invalid_encoding_before_execution(self):
        app = self.generate()
        data = self.call(app, "run", "--encoding", "bad-encoding-418", "--stdout-line", "ok",
                         "--", sys.executable, "-c", "open('unexpected','w').close()")
        self.check(data, 2)
        self.assertFalse((self.root/"unexpected").exists())

    def test_quoted_executable_and_missing_run(self):
        app = self.generate('"' + sys.executable + '" -B')
        self.assertFalse(self.check(self.call(app, "doctor"), 0)["behavior_verified"])
        self.check(self.call(app, "run", "--stdout-line", "x", "--", "missing-418-binary"), 2)

    def test_stderr_nonzero_and_repeated_checks(self):
        app = self.generate()
        args = ["run", "--exit-code", "3", "--stderr-line", "error"]
        child = ["--", sys.executable, "-c", "import sys; print('error',file=sys.stderr); sys.exit(3)"]
        self.check(self.call(app, *args, *child), 0)
        self.check(self.call(app, *args, "--stderr-line", "error", *child), 1)

    def test_working_cli_with_spaces_and_control(self):
        target = self.root / "checkout total.py"
        target.write_text("import sys\nprint('due', int(sys.argv[1]) - 1)\n", encoding="utf8")
        runner = self.generate()
        args = ["run", "--stdout-line", "due 4", "--", sys.executable, "-B", str(target)]
        self.check(self.call(runner, *args, "5"), 0)
        self.check(self.call(runner, *args, "6"), 1)



    def test_exact_output_both_drivers(self):
        token = ["--stdout-line", "ready"]
        exact = ["--exact", *token]
        child = ["--", sys.executable, "-I", "-B", "-c"]
        for driver in [(self.generate(), "run"), (SCRIPTS/"verify_cli.py",)]:
            for flags, code, status in [
                (token, "print('ready');print('failed')", 0),
                (exact, "print('ready')", 0),
                (exact, "print('ready');print('failed')", 1),
                (exact, "print('ready');print()", 1),
                (exact, "print('ready');raise SystemExit(3)", 1),
                (exact, "import sys;print('ready');print('x',file=sys.stderr)", 1),
                (exact + ["--stdout-line", "done"], "print('done');print('ready')", 1),
                (exact + ["--stderr-line", "x"], "import sys;print('ready');print('x',file=sys.stderr)", 0),
            ]:
                with self.subTest(driver=driver, code=code, flags=flags):
                    report = self.check(self.call(*driver, *flags, *child, code), status)
                    if len(driver) == 2:
                        self.assertIs(report["behavior_verified"], status == 0)
                    if "--exact" in flags:
                        self.assertEqual([c["stream"] for c in report["checks"]], ["stdout", "stderr"])

    def test_both_drivers_count_occurrences(self):
        for driver in [(self.generate(), "run"), (SCRIPTS/"verify_cli.py",)]:
            with self.subTest(script=driver[0]):
                args = [*driver, "--stdout-line", "A", "--stdout-line", "A", "--", sys.executable, "-c"]
                self.check(self.call(*args, "print('A')"), 1)
                self.check(self.call(*args, "print('A'); print('A')"), 0)

    def test_driver_does_not_start_on_invalid_expectation(self):
        for args in [("--stdout-line", "  "), ("--encoding", "bad-encoding-418", "--stdout-line", "A")]:
            with self.subTest(options=args):
                r = self.call(SCRIPTS/"verify_cli.py", *args, "--", sys.executable, "-c",
                              "open('unexpected','w').close()")
                self.assertEqual(r.returncode, 2)
                self.assertFalse((self.root/"unexpected").exists())

    def test_shared_target_refused_before_other_writes(self):
        app = self.generate()
        original = app.read_bytes()
        (self.root/"shared.py").hardlink_to(app)
        guide = self.root/"verify-app/SKILL.md"
        guide.write_text("owned", encoding="utf8")
        result = self.call(SCRIPTS/"scaffold_verify_skill.py", "--name", "verify-app",
                           "--output-dir", ".", "--app-cmd", "changed", "--force")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(guide.read_text(encoding="utf8"), "owned")
        self.assertEqual(app.read_bytes(), original)



    def test_binary_is_not_a_clean_review(self):
        self.diff("--- a/a.py\n+++ b/a.py\n@@ -0,0 +1 @@\n+value\x00\n", 2)
        for payload in [b"\x00", b"\xff\xfe\xab"]:
            (self.root/"binary").write_bytes(payload)
            result = self.call(SCRIPTS/"deslop_diff.py", "--files", "binary")
            self.assertEqual(result.returncode, 2)

