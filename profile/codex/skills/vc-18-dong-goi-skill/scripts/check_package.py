"""Inspect Python imports and literal sibling paths in a proposed set of Skill scripts."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import sys


def test_part(name):
    return name in {"test", "tests"} or name.startswith("test_") or name.endswith("_test")


def validate_path(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("link")
    return info.st_mode


def sources(root, name):
    folder = root / name
    validate_path(folder)
    todo = [folder / "scripts"]
    while todo:
        item = todo.pop()
        mode = validate_path(item)
        if stat.S_ISDIR(mode):
            if item.name not in {"__pycache__", "test", "tests"}:
                todo.extend(sorted(item.iterdir(), reverse=True))
        elif item.suffix == ".py" and not test_part(item.stem):
            if not stat.S_ISREG(mode):
                raise ValueError("non_file")
            yield item


def imports(node):
    if isinstance(node, ast.Import):
        yield from (entry.name for entry in node.names)
    elif isinstance(node, ast.ImportFrom):
        if node.module:
            yield node.module
        else:
            yield from (entry.name for entry in node.names)
    elif isinstance(node, ast.Call) and node.args:
        f, arg = node.func, node.args[0]
        key = getattr(f, "id", None) or getattr(f, "attr", None)
        if key in {"import_module", "__import__"} and isinstance(arg, ast.Constant) and type(arg.value) is str:
            yield arg.value


def sibling(node, level):
    if not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.Div):
        return False
    base = node.left
    if not isinstance(base, ast.Subscript) or not isinstance(base.slice, ast.Constant) or base.slice.value != level:
        return False
    return ast.unparse(base.value) in {"Path(__file__).resolve().parents", "Path(__file__).parents"}


def path_issue(target, groups, files):
    if not re.fullmatch(r"[a-z0-9_-]+/scripts/(?:[\w-]+/)*[\w-]+\.py", target):
        return "unknown_path"
    p = Path(target)
    if test_part(p.stem) or any(k in {"tests", "test"} for k in p.parts[2:-1]):
        return "test_path"
    if p.parts[0] not in groups:
        return "undeclared_peer"
    if target not in files:
        return "missing_peer"
    return None


def adjacent(file, node):
    """Return None outside the supported forms, or an empty target for an ambiguous name."""
    direct = isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "with_name"
    if direct:
        base = node.func.value
        arg = node.args[0] if len(node.args) == 1 and not node.keywords else None
        if not node.args and len(node.keywords) == 1 and node.keywords[0].arg == "name":
            arg = node.keywords[0].value
    elif (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)
          and isinstance(node.left, ast.Attribute) and node.left.attr == "parent"):
        base, arg = node.left.value, node.right
    else:
        return None
    if ast.unparse(base) not in {"Path(__file__)", "Path(__file__).resolve()"}:
        return None
    if not isinstance(arg, ast.Constant) or type(arg.value) is not str:
        return "" if direct else None
    name = arg.value
    if not name.lower().endswith(".py"):
        return None
    if direct and "/" in name:
        return ""
    return Path(file).parent.as_posix() + "/" + name


def examine(file, tree, groups, files):
    level = len(Path(file).parts) - 1
    for node in ast.walk(tree):
        for module in imports(node):
            if any(test_part(part) for part in module.split(".")):
                yield "test_import", dict(file=file, line=node.lineno, target=module)
        target = adjacent(file, node)
        if sibling(node, level):
            target = node.right.value if isinstance(node.right, ast.Constant) and type(node.right.value) is str else ""
        if target is not None:
            reason = path_issue(target, groups, files)
            yield reason, dict(file=file, line=node.lineno, target=target if reason != "unknown_path" else None)


def scan(root, groups):
    if len(set(groups)) != len(groups) or any(not re.fullmatch("[a-z0-9][a-z0-9_-]*", g) for g in groups):
        raise ValueError("skill_name")
    files, trees = {}, {}
    for group in sorted(groups):
        start = len(files)
        for path in sources(root, group):
            rel = path.relative_to(root).as_posix()
            with path.open("rb") as handle:
                raw = handle.read(524289)
            if len(raw) > 524288 or len(files) >= 256:
                raise ValueError("limit")
            files[rel] = hashlib.sha256(raw).hexdigest()
            tree = ast.parse(raw.decode("utf-8-sig"), filename=rel)
            compile(tree, rel, "exec", dont_inherit=True)
            trees[rel] = tree
        if start == len(files):
            raise ValueError("no_scripts")
    findings, edges = [], []
    for file, tree in trees.items():
        for kind, loc in examine(file, tree, groups, files):
            if kind:
                findings.append(dict(kind=kind, **loc))
            else:
                edges.append(loc)
    return int(bool(findings)), dict(files=files, edges=edges, findings=findings)


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("root", type=Path, help="Parent directory of the proposed Skills")
    cli.add_argument("skills", nargs="+", help="Explicit names supplied together")
    args = cli.parse_args()
    try:
        code, data = scan(args.root.resolve(strict=True), args.skills)
    except (ValueError, OSError, RecursionError, SyntaxError) as exc:
        msg = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        code, data = 2, dict(error=msg)
    print(json.dumps(dict(data, scope="static_script_layout", passed=code == 0, runtime_verified=False)))
    return code


if __name__ == "__main__":
    sys.exit(main())
