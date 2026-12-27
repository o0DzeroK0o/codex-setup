"""Inspect a project or render the approved Codex project template. All actions are read-only."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def inspect_project(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"Expected a project directory: {root}")
    ancestors = [*reversed(root.parents), root]
    def git(*args):
        env = dict(os.environ, LC_ALL="C", LANG="C", GIT_OPTIONAL_LOCKS="0")
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              encoding="utf-8", errors="replace", env=env)
    guides, effective = [], []
    report = {"project": str(root), "instructions": guides, "effective_instructions": effective, "git": "unknown",
              "repository": None, "root_instructions": (root / "AGENTS.md").is_file()}
    try:
        for folder in ancestors:
            candidates = [folder / name for name in ("AGENTS.override.md", "AGENTS.md")
                          if (folder / name).is_file()]
            guides.extend(str(guide) for guide in candidates)
            for guide in candidates:
                if guide.read_text(encoding="utf-8-sig", errors="replace").strip():
                    effective.append(str(guide))
                    break
        top = git("rev-parse", "--show-toplevel")
        if top.returncode:
            msg = top.stderr.strip()
            if "not a git repository" in msg and not any(
                    os.path.lexists(folder / ".git") for folder in ancestors):
                report["git"] = "none"
            else:
                report["error"] = msg or f"git exited {top.returncode}"
            return report
        repo = Path(top.stdout.strip()).resolve()
        report["repository"] = str(repo)
        layout = git("rev-parse", "--path-format=absolute", "--git-dir", "--git-common-dir")
        dirs = layout.stdout.splitlines()
        if layout.returncode or len(dirs) != 2:
            report["error"] = layout.stderr.strip() or "Cannot determine Git directory layout"
            return report
        linked = Path(dirs[0]).resolve() != Path(dirs[1]).resolve()
        report["git"] = "parent" if repo != root else ("worktree" if linked else "root")
        report["linked_worktree"] = linked
    except OSError as error:
        report["error"] = str(error)
    return report


def template():
    return Path(__file__).with_name("project-template.md").read_bytes()

def contains_template(path):
    canonical = template().decode("utf-8").splitlines()
    lines = iter(path.read_text(encoding="utf-8-sig").splitlines())
    return all(any(candidate == line for candidate in lines) for line in canonical if line.strip())


def index_links_to(index, journal):
    from markdown_it import MarkdownIt

    for block in MarkdownIt("commonmark").parse(index.read_text(encoding="utf-8-sig")):
        for token in block.children or ():
            if token.type == "link_open":
                path = token.attrGet("href").partition("#")[0]
                if path in (journal, "./" + journal):
                    return True
    return False


def setup_errors(root, journal):
    errors = []
    if inspect_project(root)["git"] not in ("root", "worktree", "parent"):
        errors.append("Cannot verify Git repository")
    for name in ("AGENTS.md", ".gitignore", "docs/README.md"):
        if not (root / name).is_file():
            errors.append("Missing " + name)
    instructions = root / "AGENTS.md"
    if instructions.is_file() and not contains_template(instructions):
        errors.append("Incomplete project template")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{6}-[a-z0-9]+(?:-[a-z0-9]+)*\.md", journal):
        errors.append("Expected a timestamped journal filename")
    else:
        path = root / "docs" / journal
        if not path.is_file() or not path.read_text(encoding="utf-8-sig").strip():
            errors.append("Missing or empty journal")
        index = root / "docs/README.md"
        if index.is_file():
            try:
                if not index_links_to(index, journal):
                    errors.append(f"Link to {journal} from docs/README.md")
            except ImportError:
                errors.append("Install markdown-it-py to verify the journal index")
            except (OSError, UnicodeError) as error:
                errors.append(f"Cannot read docs/README.md: {error}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("template", help="Write the canonical UTF-8 project template to stdout")
    sub.add_parser("inspect", help="Report Git and instruction paths as JSON").add_argument("root", type=Path)
    sub.add_parser("verify-template", help="Check that the full template is present").add_argument("file", type=Path)
    setup = sub.add_parser("verify-setup", help="Check setup files, journal name, Git topology and template")
    setup.add_argument("root", type=Path)
    setup.add_argument("journal", help="Journal filename within docs/")
    args = parser.parse_args()
    if args.action == "template":
        sys.stdout.buffer.write(template())
        return 0
    if args.action == "verify-template":
        valid = contains_template(args.file)
        print(json.dumps({"complete_template": valid}))
        return 0 if valid else 1
    if args.action == "verify-setup":
        errors = setup_errors(args.root, args.journal)
        print(json.dumps({"errors": errors}))
        return 1 if errors else 0
    result = inspect_project(args.root)
    print(json.dumps(result, ensure_ascii=True))
    return 2 if result["git"] == "unknown" else 0


if __name__ == "__main__":
    raise SystemExit(main())
