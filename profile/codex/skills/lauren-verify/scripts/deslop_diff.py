"""Read-only diff checker for comment drift, swallowed errors, any casts, nesting, and large files."""

import argparse
import io
import tokenize
from collections import Counter
from pathlib import Path
import json
import re
import subprocess
import sys

DIRECTIVE_RE = re.compile(
    r"(?i)(?:\bnoqa\b|type:\s*ignore|\beslint-disable\b|@ts-|\bpylint:|\bfmt:)"
)
SWALLOWED_PY_RE = re.compile(r"^\s*except(?:\s+[^:]+)?\s*:\s*pass\b")
SWALLOWED_JS_RE = re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}")
ANY_CAST_RE = re.compile(r"(?::\s*any\b|\bas\s+any\b)")
HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
INLINE_SLASH_COMMENT_RE = re.compile(r"(?<!:)//")

JS_TS_EXTS = {".ts", ".tsx", ".js", ".jsx"}
NON_CODE_COMMENT_EXTS = {".md", ".markdown", ".rst", ".txt"}


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 2


def is_comment_line(text, suffix):
    if suffix in NON_CODE_COMMENT_EXTS:
        return False
    stripped = text.lstrip()
    return stripped.startswith("#") or stripped.startswith("//")


def has_added_comment(text, suffix):
    if suffix in NON_CODE_COMMENT_EXTS:
        return False
    stripped = text.lstrip()
    if not stripped:
        return False
    if stripped.startswith("#!"):
        return False
    if suffix in {".py", ".pyi"}:
        try:
            for token in tokenize.generate_tokens(io.StringIO(stripped).readline):
                if token.type == tokenize.COMMENT:
                    return not DIRECTIVE_RE.search(token.string)
        except (tokenize.TokenError, IndentationError):
            return False
        return False
    if stripped.startswith("#") or stripped.startswith("//"):
        return not DIRECTIVE_RE.search(stripped)
    for match in INLINE_SLASH_COMMENT_RE.finditer(text):
        pos = match.start()
        prefix = text[:pos]
        if prefix.count('"') % 2 == 1 or prefix.count("'") % 2 == 1:
            continue
        comment_body = text[pos:]
        if not DIRECTIVE_RE.search(comment_body):
            return True
    return False


def nesting_depth(text, indent_width):
    lead_len = len(text) - len(text.lstrip(" \t"))
    lead = text[:lead_len]
    return lead.count("\t") + (lead.count(" ") // indent_width)


ASSERTION = re.compile(r"^\s*(?:assert\b|self\.assert\w+\(|expect\(|(?:\w+\.)?assert\.\w+\()")


def patch_path(header):
    text = header[4:].split("\t", 1)[0]
    if text == "/dev/null":
        return None
    if text.startswith('"'):
        raise ValueError("quoted patch path unsupported, use git -c core.quotePath=false")
    if text.startswith(("a/", "b/")):
        text = text[2:]
    path = Path(text)
    if not path.parts or path.anchor or ".." in path.parts or ":" in text or "\\" in text:
        raise ValueError("expected a relative patch path inside the selected directory")
    return text


def test_source(name):
    path = Path(name)
    return (path.name.startswith("test_") or path.stem.endswith(("_test", ".test", ".spec"))
            or any(part in {"tests", "test", "__tests__"} for part in path.parts))


TEST_DEF = re.compile(r"^\s*(?:(?:async\s+)?def\s+test\w*\s*\(|(?:it|test)(?:\.each)?\s*\()")
SELECTION = re.compile(r"^\s*(?:@?(?:unittest\.|pytest\.(?:mark\.)?|self\.)?"
                       r"(?:skip\w*|xfail|importorskip|SkipTest)\b|(?:it|test|describe)\.(?:skip|only|todo)\b"
                       r"|(?:pytestmark|__test__|__unittest_skip__)\s*=|(?:def\s+)?load_tests\s*\()")


def review_hunk(rows, old, new, findings):
    """Rows use the old line coordinate for removals and the new one otherwise."""
    def flag(path, line, side, kind, message):
        findings.append(dict(file=path, line=line, side=side, kind=kind, message=message))

    if old and test_source(old) and any(tag == " " and ASSERTION.match(text) for tag, _, text in rows):
        removed = [(n, s) for tag, n, s in rows if tag == "-" and s.strip()]
        added = [s for tag, _, s in rows if tag == "+" and s.strip()]
        if removed and [s for _, s in removed] != added and not any(ASSERTION.match(s) for _, s in removed):
            flag(old, removed[0][0], "old", "test_context",
                 "An assertion is unchanged nearby. Check its arguments, inputs and control flow.")

    for index, (tag, number, text) in enumerate(rows):
        if tag == "-" and test_source(old) and TEST_DEF.match(text):
            flag(old, number, "old", "removed_test", "Check the removed or rewritten test and its replacement.")
        if tag == "+" and test_source(new) and SELECTION.match(text):
            flag(new, number, "new", "test_selection", "Confirm the required cases still run.")
        if tag == " " and (index and rows[index-1][0] != " " or index+1 < len(rows) and rows[index+1][0] != " "):
            if has_added_comment(text, Path(new).suffix.lower()):
                flag(new, number, "new", "adjacent_comment", "Compare this existing comment with the edited code.")


def read_hunk(lines, i, match, old, new, added, findings=None):
    old_no, left, new_no, right = [int(x) if x is not None else 1 for x in match.groups()]
    if (left and not old_no) or (right and not new_no):
        raise ValueError("line numbers must start at 1")
    edits = 0
    removed, replacements = [], 0
    rows = []
    while left or right:
        if i >= len(lines):
            raise ValueError("truncated hunk")
        body = lines[i]
        i += 1
        if body.startswith("\\ "):
            continue
        if body[:1] not in {"+", "-", " "}:
            raise ValueError("invalid hunk line")
        tag, text = body[0], body[1:]
        if findings is not None:
            rows.append((tag, old_no if tag == "-" else new_no, text))
        edits += int(tag != " ")
        if tag != "+":
            if not left or not old:
                raise ValueError("old line count mismatch")
            if tag == "-" and test_source(old) and ASSERTION.match(text):
                removed.append((old, old_no))
            left -= 1
            old_no += 1
        if tag != "-":
            if not right or not new:
                raise ValueError("new line count mismatch")
            if tag == "+":
                added.append((new, new_no, text))
                replacements += int(bool(test_source(new) and ASSERTION.match(text)))
            right -= 1
            new_no += 1
    if not edits:
        raise ValueError("hunk has no changes")
    if findings is not None:
        review_hunk(rows, old, new, findings)
        if removed and replacements:
            findings.append(dict(file=old, line=removed[0][1], side="old", kind="changed_assertion",
                                 message="Compare expectations and run a counterexample even if counts match."))
    return i, removed, replacements


def parse_unified_diff(diff_text, findings=None):
    added, touched, lost = [], [], []
    reviews, deleted = [], []
    pending = False
    old = new = None
    if "\x00" in diff_text:
        raise ValueError("binary patch")
    lines = diff_text.splitlines()
    i = hunks = 0
    while i < len(lines):
        raw = lines[i]
        i += 1
        if pending and not raw.startswith("@@"):
            raise ValueError("missing text hunk after file headers")
        if raw.startswith("diff --git "):
            old = new = None
        if raw.startswith("--- "):
            if i == len(lines) or not lines[i].startswith("+++ "):
                raise ValueError("missing +++ header")
            old, new = patch_path(raw), patch_path(lines[i])
            i += 1
            pending = True
            if old and not new and old not in deleted:
                deleted.append(old)
            if new and new not in touched:
                touched.append(new)
            continue
        if raw.startswith(("Binary files ", "GIT binary patch", "@@@")):
            raise ValueError("binary or combined diff requires a separate review")
        if not raw.startswith("@@"):
            if raw.startswith(("+", "-")) and raw != "-- ":
                raise ValueError("unexpected line outside a hunk")
            continue
        match = HUNK_RE.match(raw)
        if not match or not (old or new):
            raise ValueError("invalid unified diff header")
        pending = False
        hunks += 1
        i, removed, replacements = read_hunk(lines, i, match, old, new, added, findings)
        if removed:
            reviews.append(dict(file=old, old_lines=[n for _, n in removed], replacements=replacements))
            if len(removed) > replacements:
                lost.append((*removed[0], len(removed) - replacements))
    if pending or not hunks:
        raise ValueError("no text hunks to review")
    if findings is not None:
        for name in deleted:
            if test_source(name):
                findings.append(dict(file=name, line=1, side="old", kind="deleted_test_file",
                                     message="Check the deleted test file and replacement coverage."))
    return added, touched, reviews, lost, deleted


def load_files_as_added(file_args, cwd):
    added = []
    touched = []
    for raw_path in file_args:
        path = Path(raw_path)
        resolved = path if path.is_absolute() else (cwd / path)
        if not resolved.is_file():
            raise FileNotFoundError(f"file not found: {raw_path}")
        display = raw_path.replace("\\", "/")
        touched.append(display)
        text = resolved.read_text(encoding="utf-8-sig")
        if "\x00" in text:
            raise ValueError(f"binary file: {raw_path}")
        for idx, line in enumerate(text.splitlines(), 1):
            added.append((display, idx, line))
    return added, touched


def run_git_diff(cwd, args):
    cmd = ["git", "-c", "core.quotePath=false", "diff", "--no-ext-diff", "--no-textconv", "--no-color", *args, "--"]
    try:
        result = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=30
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"git diff failed: {exc}") from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip() or f"exit {result.returncode}"
        raise RuntimeError(f"git diff failed: {detail}")
    return result.stdout


def inspect_entries(added, touched, cwd, max_nesting, indent_width, max_lines):
    findings = []

    by_line = {(path, num): line for path, num, line in added}
    for file_path, line_no, text in added:
        suffix = Path(file_path).suffix.lower()
        stripped = text.strip()
        if not stripped or suffix in NON_CODE_COMMENT_EXTS:
            continue

        if has_added_comment(text, suffix):
            findings.append({
                "file": file_path,
                "line": line_no,
                "kind": "added_comment",
                "message": "Check this comment against current behavior. Preserve rationale and constraints.",
            })

        py_risk = False
        if suffix in {".py", ".pyi"} and stripped.startswith("except"):
            following = by_line.get((file_path, line_no + 1), "")
            py_risk = (SWALLOWED_PY_RE.match(text) or re.match(r"^except\s*:\s*(?:#.*)?$", stripped)
                       or (re.match(r"^except\s+[^:]+:\s*(?:#.*)?$", stripped)
                           and re.match(r"^\s*pass\b", following)))
        if py_risk or (suffix in JS_TS_EXTS and SWALLOWED_JS_RE.search(text)):
            findings.append({
                "file": file_path,
                "line": line_no,
                "kind": "swallowed_exception",
                "message": "Review bare except, pass or empty catch. Confirm the intended error behavior.",
            })

        if suffix in JS_TS_EXTS and ANY_CAST_RE.search(text):
            findings.append({
                "file": file_path,
                "line": line_no,
                "kind": "any_cast",
                "message": "Added `any` type annotation or cast.",
            })

        if not is_comment_line(text, suffix):
            depth = nesting_depth(text, indent_width)
            if depth >= max_nesting:
                findings.append({
                    "file": file_path,
                    "line": line_no,
                    "kind": "deep_nesting",
                    "message": f"Nesting depth {depth} >= {max_nesting}.",
                })

    for file_path in touched:
        p = Path(file_path)
        resolved = p if p.is_absolute() else (cwd / p)
        if not resolved.is_file():
            continue
        try:
            line_count = len(resolved.read_text(encoding="utf-8-sig", errors="replace").splitlines())
        except OSError:
            continue
        if line_count > max_lines:
            findings.append({
                "file": file_path,
                "line": line_count,
                "kind": "large_file",
                "message": f"File has {line_count} lines (> {max_lines}).",
            })

    counts = dict(sorted(Counter(f["kind"] for f in findings).items()))
    return {
        "passed": len(findings) == 0,
        "counts": counts,
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    parser.add_argument("--review", action="store_true",
                        help="Flag test changes and nearby comments in a diff, including unchanged context.")
    source.add_argument("--git-base", metavar="REF", help="Inspect a revision against the working tree")
    source.add_argument("--staged", action="store_true", help="Inspect `git diff --cached`")
    source.add_argument("--diff-file", metavar="PATH", help="Inspect a nonempty unified text diff")
    source.add_argument("--files", nargs="+", metavar="PATH", help="Inspect whole files as added lines")
    parser.add_argument("--max-nesting", type=int, default=4, help="Flag nesting depth >= N (default: 4)")
    parser.add_argument("--indent-width", type=int, default=4, help="Spaces per nesting level (default: 4)")
    parser.add_argument("--max-lines", type=int, default=1000, help="Flag touched files > N lines (default: 1000)")
    parser.add_argument("--cwd", default=".", help="Base directory for git diff and file lookup")
    args = parser.parse_args()
    if args.review and args.files:
        return fail("--review requires a diff with a baseline")
    extra = [] if args.review else None

    if args.max_nesting < 1 or args.indent_width < 1 or args.max_lines < 1:
        return fail("--max-nesting, --indent-width, and --max-lines must be >= 1")

    cwd = Path(args.cwd).resolve()
    if not cwd.is_dir():
        return fail(f"--cwd is not a directory: {args.cwd}")

    reviews, lost, deleted = [], [], []
    try:
        if args.files:
            added, touched = load_files_as_added(args.files, cwd)
        elif args.diff_file:
            diff_path = Path(args.diff_file)
            resolved = diff_path if diff_path.is_absolute() else (cwd / diff_path)
            if not resolved.is_file():
                return fail(f"diff file not found: {args.diff_file}")
            patch = resolved.read_text(encoding="utf-8-sig")
            if not patch.strip():
                return fail("empty patch file")
            added, touched, reviews, lost, deleted = parse_unified_diff(patch, extra)
        else:
            if args.git_base and args.git_base.startswith("-"):
                return fail("expected a revision, not a git option")
            opts = ["--cached"] if args.staged else ([args.git_base] if args.git_base else [])
            opts.insert(0, "--unified=3" if args.review else "--unified=0")
            added, touched, reviews, lost, deleted = parse_unified_diff(run_git_diff(cwd, opts), extra)
        if not args.files and any(not (cwd / name).resolve().is_relative_to(cwd) for name in touched):
            return fail("patch path resolves outside cwd")
    except (ValueError, RuntimeError, OSError) as exc:
        return fail(str(exc))

    report = inspect_entries(added, touched, cwd, args.max_nesting, args.indent_width, args.max_lines)
    for path, number, count in lost:
        report["findings"].append(dict(file=path, line=number, side="old", kind="removed_assertion",
                                       message=f"Net loss of {count} assertion(s) here. Check replacement coverage."))
    report["findings"].extend(extra or [])
    report["passed"] = not report["findings"]
    report["counts"] = dict(sorted(Counter(item["kind"] for item in report["findings"]).items()))
    mode = ("files" if args.files else "patch" if args.diff_file else "staged" if args.staged
            else "base" if args.git_base else "unstaged")
    report["scope"] = dict(mode=mode, review=args.review, added_lines=len(added), files=touched,
                           deleted_files=deleted, assertion_review=reviews,
                           changed_assertion_hunks=len(reviews), checks_behavior=False)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
