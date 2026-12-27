"""Read-only, shallow inventory of common harness paths."""
import argparse
import json
import os
import stat
from pathlib import Path

NAMES = ("AGENTS.md", "CLAUDE.md", "package.json", "pyproject.toml", "Makefile", "tox.ini", "ruff.toml", ".ruff.toml", "tsconfig.json", "biome.json", ".pre-commit-config.yaml", ".eslintrc.json", "eslint.config.js", "eslint.config.mjs", "eslint.config.cjs", ".gitlab-ci.yml", "azure-pipelines.yml")

# Windows junctions can report directory mode even when inspected with lstat.
_LINK_TAGS = (
    getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", 0xA0000003),
    getattr(stat, "IO_REPARSE_TAG_SYMLINK", 0xA000000C),
)
_INVALID_ROOT = "root must be an existing directory"


def _is_plain(path, kind):
    try:
        info = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return False
    return (stat.S_IFMT(info.st_mode) == kind
            and getattr(info, "st_reparse_tag", 0) not in _LINK_TAGS)


def inventory(root):
    """Follow the caller's root and inspect its entries in a stable tree.

    Accept a nonempty string or a path-like object returning a nonempty string.
    A directory can be replaced between a metadata check and enumeration.
    These path-based checks cannot enforce containment during concurrent changes.
    """
    root = os.fspath(root)
    if root == "":
        raise ValueError(_INVALID_ROOT)
    root = Path(root)
    try:
        is_directory = stat.S_ISDIR(root.stat().st_mode)
    except (FileNotFoundError, NotADirectoryError):
        is_directory = False
    if not is_directory:
        raise ValueError(_INVALID_ROOT)

    found = [name for name in NAMES if _is_plain(root / name, stat.S_IFREG)]
    github = root / ".github"
    workflows = github / "workflows"
    if _is_plain(github, stat.S_IFDIR) and _is_plain(workflows, stat.S_IFDIR):
        found.extend(
            p.relative_to(root).as_posix()
            for p in workflows.iterdir()
            if p.suffix.lower() in (".yml", ".yaml") and _is_plain(p, stat.S_IFREG)
        )
    return sorted(found)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", help="repository root to inspect")
    args = parser.parse_args()
    try:
        signals = inventory(args.root)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"signals": signals, "note": "Paths only; inspect contents and execution separately."}, indent=2))

if __name__ == "__main__":
    main()
