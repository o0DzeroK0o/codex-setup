"""Static checks for local Codex guides. Never execute linked files."""
import argparse
import json
from pathlib import Path
import re
import time
import sys
from urllib.parse import unquote


def local(root, name):
    path = Path(name)
    if not name or path.anchor or ":" in name or ".." in path.parts:
        raise ValueError(f"unsafe path {name!r}")
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"outside root {name}")
    return target


def check(path):
    body = path.read_text(encoding="utf-8-sig")
    errors = []
    if not body.strip() or "\0" in body:
        errors.append("empty or binary")
    if path.name == "SKILL.md":
        lines = body.splitlines()
        if lines[:1] != ["---"] or "---" not in lines[1:]:
            errors.append("missing front matter")
        else:
            end = lines.index("---", 1)
            for key in ("name", "description"):
                values = [s.split(":", 1)[1].strip().strip(chr(34)+chr(39)).strip()
                          for s in lines[1:end] if s.startswith(key + ":")]
                if len(values) != 1 or not values[0] or (key == "name" and values[0] != path.parent.name):
                    errors.append("invalid " + key)
            if not any(s.strip() for s in lines[end+1:]):
                errors.append("missing instructions")
    count = 0
    for i, line in enumerate(body.splitlines(), 1):
        prose = re.sub(r"`[^`]+`", "", line)
        refs = re.findall(r"\]\(([^)\n]*)\)", prose)
        if path.name == "AGENTS.md":
            refs.extend("skills/" + s + "/SKILL.md" for s in
                        re.findall(r"`((?:vc|sop)-\d+-[a-z0-9-]+|lauren-verify)`", line))
            refs.extend(re.findall(r"\.codex/(project-workflow/[\w.-]+)", line))
        for ref in refs:
            if ref.startswith(("https://", "http://", "#", "mailto:")):
                continue
            count += 1
            try:
                link = local(path.parent, unquote(ref.split("#")[0]))
                if not link.is_file():
                    errors.append(f"{i}: missing {ref}")
            except (OSError, ValueError, RuntimeError) as exc:
                errors.append(f"{i}: {exc}")
    return dict(file=str(path), references=count, errors=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="AGENTS.md and skills/*/SKILL.md")
    parser.add_argument("--wait-change", type=int, metavar="SECONDS",
                        help="wait once for an explicit file to change (1..300)")
    parser.add_argument("files", nargs="*", help="relative AGENTS.md or SKILL.md paths")
    args = parser.parse_args()
    try:
        if args.all:
            if args.files or args.wait_change is not None:
                parser.error("--all takes no files or wait option")
            folder = local(Path.cwd(), "skills")
            guides = sorted(p for p in folder.iterdir() if not p.name.startswith(".")
                            and not p.is_symlink() and p.is_dir() and (p/"SKILL.md").is_file())
            if not guides:
                parser.error("no direct skill guides")
            args.files = ["AGENTS.md", *(f"skills/{p.name}/SKILL.md" for p in guides)]
        if not args.files:
            parser.error("supply files or --all")
        paths = [local(Path.cwd(), name) for name in args.files]
        if any(p.name not in {"AGENTS.md", "SKILL.md"} or not p.is_file() for p in paths):
            parser.error("expected existing AGENTS.md or SKILL.md")
        if args.wait_change is not None:
            if not 1 <= args.wait_change <= 300:
                parser.error("wait must be 1..300 seconds")
            def snapshot():
                return [local(Path.cwd(), name).read_bytes() for name in args.files]
            original = snapshot()
            deadline = time.monotonic() + args.wait_change
            print("ready", file=sys.stderr, flush=True)
            while snapshot() == original:
                if time.monotonic() >= deadline:
                    return 3
                time.sleep(0.15)
            time.sleep(0.15)
            paths = [local(Path.cwd(), name) for name in args.files]
        reports = [check(p) for p in paths]
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(reports, indent=2))
    return int(any(r["errors"] for r in reports))


if __name__ == "__main__":
    raise SystemExit(main())
