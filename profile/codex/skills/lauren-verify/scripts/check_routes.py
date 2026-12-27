"""Read-only audit of the local VC / SOP routing convention. Run from the Codex home."""
import argparse
from collections import Counter, defaultdict
from unicodedata import normalize
import json
from pathlib import Path
import re
import sys

NAME = r"(?:vc|sop)-[0-9]{2}-[a-z0-9-]+"
ROUTE = re.compile(r"^-\s+(.+?)\s+→\s+\x60(" + NAME + r")\x60[. ]*\s*$")
SECTION = re.compile(r"## Tự động dùng Skill (VC|SOP)\s*")
EXPECTED = {f"{group}-{i:02d}" for group, n in (("vc", 32), ("sop", 16)) for i in range(1, n + 1)}
LAUREN = "lauren-verify"


def policy_needs_review(path):
    if not path.exists():
        return False
    lines = [line.split("#", 1)[0].rstrip()
             for line in path.read_text(encoding="utf-8-sig").splitlines()]
    keywords = [i for i, line in enumerate(lines) if re.match(r"""^\s*["']?policy["']?\s*:""", line)]
    fields = [i for i, line in enumerate(lines) if "allow_implicit_invocation" in line]
    if not keywords and not fields:
        return False
    if len(keywords) != 1 or len(fields) != 1:
        return True
    start, end = keywords[0], fields[0]
    return not (start < end and lines[start] == "policy:" and
                all(not s or s.startswith(" ") for s in lines[start+1:end]) and
                re.fullmatch(r" +allow_implicit_invocation:\s*true", lines[end]))


def visible_lines(body):
    """Keep source line numbers while excluding fenced examples and HTML comments."""
    visible = []
    fence = ""
    comment = False
    for number, line in enumerate(body.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = ""
            continue
        if not comment and (opening := re.match(r" {0,3}(\x60{3,}|~{3,})", line)):
            fence = opening[1]
            continue
        parts = []
        while line:
            value, marker, line = line.partition("-->" if comment else "<!--")
            if not comment:
                parts.append(value)
            if marker:
                comment = not comment
        visible.append((number, "".join(parts).rstrip()))
    return visible, bool(fence or comment)


def inventory_issues(lines):
    slots, triggers = Counter(), defaultdict(list)
    misplaced = []
    section = None
    for number, line in lines:
        if re.match(r"^#{1,6}\s", line):
            m = SECTION.fullmatch(line)
            section = m[1].lower() if m else None
        if not (rule := ROUTE.fullmatch(line)):
            if re.match(r"\s*[-*+]\s+", line) and re.search(r"→\s*\x60?(vc|sop)-", line):
                misplaced.append(number)
            continue
        label, name = rule.groups()
        group, slot, _ = name.split("-", 2)
        slots[f"{group}-{slot}"] += 1
        key = " ".join(normalize("NFC", label).casefold().split()).rstrip(".")
        triggers[group, key].append(number)
        if group != section or not key or "→" in label:
            misplaced.append(number)
    return dict(missing_slots=sorted(EXPECTED - slots.keys()),
                extra_slots=sorted(slots.keys() - EXPECTED),
                duplicate_slots=sorted(k for k, n in slots.items() if n > 1),
                duplicate_triggers=[v for v in triggers.values() if len(v) > 1],
                misplaced_routes=misplaced)


def audit(root, full=False):
    body = (root / "AGENTS.md").read_text(encoding="utf-8-sig")
    names = {p.name for p in (root / "skills").iterdir()
             if re.fullmatch(NAME, p.name) and (p / "SKILL.md").is_file()}
    lines, unclosed = visible_lines(body)
    counts = Counter(m[2] for _, line in lines if (m := ROUTE.fullmatch(line)))
    issues = {
        "missing_routes": sorted(names - counts.keys()),
        "unknown_targets": sorted(counts.keys() - names),
        "duplicates": sorted(n for n in counts if counts[n] > 1),
        "policy_review": sorted(n for n in names | {LAUREN}
                                if policy_needs_review(root / "skills" / n / "agents/openai.yaml")),
        "missing_lauren": not ((root / "skills" / LAUREN / "SKILL.md").is_file()
                               and any(f"`{LAUREN}`" in line for _, line in lines)),
        "unclosed_markup": unclosed,
        "empty_inventory": not names,
    }
    if full:
        issues.update(inventory_issues(lines))
    return dict(passed=not any(issues.values()), full=full, routes=sum(counts.values()),
                installed=len(names), static_only=True, **issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Require VC 01–32 and SOP 01–16 in their own sections.")
    args = parser.parse_args()
    try:
        result = audit(Path.cwd(), full=args.full)
    except (OSError, UnicodeError) as exc:
        print(json.dumps(dict(error=str(exc))), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
