import errno
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from inventory import inventory


def run_cli(*args, cwd):
    cli = Path(__file__).absolute().with_name("inventory.py")
    return subprocess.run(
        [sys.executable, "-B", str(cli), *args], cwd=cwd, capture_output=True, text=True
    )


class InventoryTest(unittest.TestCase):
    def _check_paths_only(self, root, expected):
        opened = Mock(side_effect=AssertionError("inventory opened a file"))
        with patch("io.open", opened), patch("builtins.open", opened), patch("os.open", opened):
            self.assertEqual(inventory(root), expected)
        opened.assert_not_called()

    def test_empty_and_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(inventory(root), [])
            with self.assertRaises(ValueError):
                inventory(root / "missing")

    def test_empty_string_rejected_before_path_conversion(self):
        with patch("inventory.Path", side_effect=AssertionError("constructed a path")):
            with self.assertRaisesRegex(ValueError, "^root must be an existing directory$"):
                inventory("")

    def test_whitespace_reaches_path_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("inventory.Path", return_value=Path(tmp)) as make_path:
                self.assertEqual(inventory(" "), [])
            make_path.assert_called_once_with(" ")

    def test_text_pathlike_root(self):
        class Root(os.PathLike):
            def __init__(self, value):
                self.value = value

            def __fspath__(self):
                return self.value

        with patch("inventory.Path", side_effect=AssertionError("constructed a path")):
            with self.assertRaisesRegex(ValueError, "^root must be an existing directory$"):
                inventory(Root(""))

        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "Makefile").touch()
            self.assertEqual(inventory(Root(tmp)), ["Makefile"])
            for value in (".", " "):
                with (
                    self.subTest(value=value),
                    patch("inventory.Path", return_value=Path(tmp)) as make_path,
                ):
                    self.assertEqual(inventory(Root(value)), ["Makefile"])
                    make_path.assert_called_once_with(value)

    def test_cli_invalid_roots(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "package.json").touch()
            invalid = "root must be an existing directory"
            for args, message in (
                (("missing",), invalid),
                (("",), invalid),
                (("package.json",), invalid),
                ((), "the following arguments are required: root"),
            ):
                with self.subTest(args=args):
                    result = run_cli(*args, cwd=tmp)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(
                        result.stderr,
                        f"usage: inventory.py [-h] root\ninventory.py: error: {message}\n",
                    )

    def test_cli_oserror(self):
        # Inject a deterministic failure without relying on filesystem permissions.
        code = (
            "import inventory, sys\n"
            "from unittest.mock import patch\n"
            "sys.argv = ['inventory.py', '.']\n"
            "with patch.object(inventory.Path, 'lstat', side_effect=OSError('metadata unavailable')):\n"
            "    inventory.main()\n"
        )
        result = subprocess.run(
            [sys.executable, "-B", "-c", code],
            cwd=Path(__file__).absolute().parent,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            result.stderr,
            "usage: inventory.py [-h] root\ninventory.py: error: metadata unavailable\n",
        )

    def test_paths_and_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text("not parsed")
            wf = root / ".github" / "workflows"
            wf.mkdir(parents=True)
            (wf / "z.yml").write_text("not parsed")
            (wf / "ignored.txt").write_text("ignored")
            (root / "AGENTS.md").mkdir()
            expected = [".github/workflows/z.yml", "package.json"]
            expected_stdout = json.dumps(
                {"signals": expected, "note": "Paths only; inspect contents and execution separately."},
                indent=2,
            ) + "\n"
            for _ in range(2):
                self._check_paths_only(root, expected)
            for arg, cwd in ((str(root), None), (".", root)):
                with self.subTest(arg=arg):
                    result = run_cli(arg, cwd=cwd)
                    self.assertEqual(result.returncode, 0)
                    self.assertEqual(result.stderr, "")
                    self.assertEqual(result.stdout, expected_stdout)

    def test_metadata_errors_propagate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wf = root / ".github" / "workflows"
            wf.mkdir(parents=True)
            (wf / "build.yml").touch()
            real_stat = os.stat

            def fail_at_target(path, **kwargs):
                if Path(path) == target:
                    raise error
                return real_stat(path, **kwargs)

            for target in (root, root / "package.json", wf.parent, wf, wf / "build.yml"):
                for code in (errno.EACCES, errno.EIO, errno.EBADF):
                    error = OSError(code, "metadata failure")
                    with (
                        self.subTest(target=target.name, code=code),
                        patch.object(os, "stat", fail_at_target),
                    ):
                        with self.assertRaises(type(error)) as caught:
                            inventory(root)
                        self.assertIs(caught.exception, error)

    def test_absent_entries_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            for error in (FileNotFoundError, NotADirectoryError):
                with self.subTest(error=error), patch.object(Path, "lstat", side_effect=error):
                    self.assertEqual(inventory(tmp), [])

    def test_workflow_listing_error_propagates(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".github" / "workflows").mkdir(parents=True)
            with patch.object(Path, "iterdir", side_effect=PermissionError("listing denied")):
                with self.assertRaisesRegex(PermissionError, "listing denied"):
                    inventory(tmp)

    def test_symlink_not_followed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "target"
            target.write_text("x")
            wf = root / ".github" / "workflows"
            wf.mkdir(parents=True)
            try:
                (root / "package.json").symlink_to(target)
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EPERM, errno.ENOTSUP) and getattr(exc, "winerror", None) != 1314:
                    raise
                self.skipTest(f"symlink creation unavailable: {exc}")
            (wf / "link.yml").symlink_to(target)
            self.assertEqual(inventory(root), [])

    def _check_links(self, root, links, expected):
        # Guard both pathlib calls and direct os.stat probes of the fixture.
        real_stat = os.stat

        def guarded_stat(path, *, follow_symlinks=True, **kwargs):
            path = Path(path)
            if path != root and follow_symlinks:
                self.fail(f"followed a path below the root: {path}")
            for parent in path.parents:
                if parent != root:
                    self.assertNotIn(parent, links, f"inspected a child of a link: {path}")
            if not follow_symlinks and path in links:
                return links[path]
            return real_stat(path, follow_symlinks=follow_symlinks, **kwargs)

        def guarded_lstat(path, **kwargs):
            return guarded_stat(path, follow_symlinks=False, **kwargs)

        with patch.object(os, "stat", guarded_stat), patch.object(os, "lstat", guarded_lstat):
            self._check_paths_only(root, expected)

    def test_only_explicit_root_follows_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wf = root / ".github" / "workflows"
            wf.mkdir(parents=True)
            (root / "Makefile").touch()
            (wf / "build.YAML").touch()
            (wf / "directory.yml").mkdir()
            symlink = SimpleNamespace(st_mode=stat.S_IFLNK)
            links = {
                root / "package.json": symlink,
                wf / "link.yml": symlink,
                root / "ruff.toml": SimpleNamespace(st_mode=stat.S_IFREG, st_reparse_tag=0xA000000C),
            }
            for path in links:
                path.touch()
            links[root] = symlink
            self._check_links(root, links, [".github/workflows/build.YAML", "Makefile"])

    def _check_directory_link(self, root, link, mode, tag=0):
        links = {link: SimpleNamespace(st_mode=mode, st_reparse_tag=tag)}
        forbidden = AssertionError("enumerated workflows through a link")
        with (
            self.subTest(link=link.name, tag=tag),
            patch.object(Path, "iterdir", side_effect=forbidden),
            patch.object(os, "listdir", side_effect=forbidden),
            patch.object(os, "scandir", side_effect=forbidden),
        ):
            self._check_links(root, links, ["package.json"])

    def test_directory_link_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            github = root / ".github"
            wf = github / "workflows"
            wf.mkdir(parents=True)
            (wf / "y.yml").touch()
            (root / "package.json").touch()
            for link in (github, wf):
                self._check_directory_link(root, link, stat.S_IFLNK)
                self._check_directory_link(root, link, stat.S_IFDIR, 0xA0000003)


@unittest.skipUnless(sys.platform == "win32", "requires Windows junctions")
class WindowsJunctionTest(unittest.TestCase):
    def test_github_junction(self):
        self._check_junction(".github")

    def test_workflows_junction(self):
        self._check_junction(".github/workflows")

    def _check_junction(self, position):
        from _winapi import CreateJunction

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            link = root / position
            link.parent.mkdir(parents=True)
            (root / "package.json").touch()
            outside = Path(tmp) / "outside"
            wf = outside / "workflows" if position == ".github" else outside
            wf.mkdir(parents=True)
            (wf / "y.yml").touch()
            (outside / "Makefile").touch()
            try:
                CreateJunction(str(outside), str(link))
            except OSError as exc:
                if exc.winerror not in (1, 5, 50, 1314):
                    raise
                self.skipTest(f"junction creation unavailable: {exc}")
            try:
                self.assertEqual(link.lstat().st_reparse_tag, stat.IO_REPARSE_TAG_MOUNT_POINT)
                self.assertEqual(inventory(root), ["package.json"])
                self.assertEqual(inventory(link), ["Makefile"])
            finally:
                link.rmdir()

if __name__ == "__main__":
    unittest.main()
