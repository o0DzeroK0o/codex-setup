"""Read a pinned inventory with targets.*.after or sha256. No test execution."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import stat
import sys

# Reuse path, redirect, file stability and size protections of the existing plan reader.
local = runpy.run_path(str(Path(__file__).with_name("resume_check.py")))
require = local["require"]


def read_inventory(root, manifest, pin):
    local["digest"](pin)
    path = root
    local["checked_name"](manifest)
    for part in manifest.split("/"):
        path = path / part
        local["plain"](path.lstat())
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "non_file")
    with path.open("rb") as f:
        raw = f.read(262145)
    require(0 < len(raw) <= 262144, "size")
    require(hashlib.sha256(raw).hexdigest() == pin, "pin_mismatch")
    doc = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=local["unique"])
    require(type(doc) is dict and ("targets" in doc) != ("sha256" in doc), "schema")
    table = doc.get("targets", doc.get("sha256"))
    require(type(table) is dict and 1 <= len(table) <= 1024, "inventory")
    return table, "targets" in doc


def normalized(value):
    require(type(value) is str, "digest")
    local["digest"](value.lower())
    return value.lower()


def apply_inventory(marks, names, table, detailed, followup):
    for name, row in table.items():
        key = local["checked_name"](name)
        require(names.setdefault(key, name) == name, "duplicate_path")
        require(len(names) <= 1024, "inventory")
        if detailed:
            require(type(row) is dict, "target")
        if followup:
            require(detailed and "before" in row, "before")
            old = None if row["before"] is None else normalized(row["before"])
            require(name not in marks or marks[name] == old, "discontinuous")
        marks[name] = normalized(row.get("after") if detailed else row)


def reject_prefix_conflicts(names):
    for key in names:
        parts = key.split("/")
        for i in range(1, len(parts)):
            require("/".join(parts[:i]) not in names, "file_as_directory")


def final_marks(root, steps):
    require(1 <= len(steps) <= 16, "step_count")
    marks, names, pins = {}, {}, set()
    for index, (manifest, pin) in enumerate(steps):
        table, detailed = read_inventory(root, manifest, pin)
        require(pin not in pins, "repeated_manifest")
        pins.add(pin)
        apply_inventory(marks, names, table, detailed, followup=index > 0)
    if len(steps) > 1:
        reject_prefix_conflicts(names)
    return marks


def compare(root, manifest, pin, then=()):
    local["plain"](root.lstat())
    require(root.is_dir(), "invalid_root")
    root = root.resolve(strict=True)
    steps = [(manifest, pin), *then]
    marks = final_marks(root, steps)
    changed, missing = [], []
    remaining = local["MAX_TOTAL"]
    for name in sorted(marks):
        actual, used = local["inspect"](root, name, remaining)
        remaining -= used
        if actual is None:
            missing.append(name)
        elif actual != marks[name]:
            changed.append(name)
    receipt = (dict(manifest_sha256s=[p for _, p in steps]) if then
               else dict(manifest_sha256=pin))
    return dict(
        checked=len(marks), matched=len(marks)-len(changed)-len(missing),
        missing=missing, changed=changed, **receipt
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("root", type=Path)
    parser.add_argument("manifest", help="relative to root, use /")
    parser.add_argument("pin", help="independent SHA-256 of the manifest")
    parser.add_argument(
        "--then", action="append", nargs=2, default=[], metavar=("MANIFEST", "PIN"),
        help="append an ordered targets manifest with before and after hashes"
    )
    args = parser.parse_args()
    try:
        later = [(name, pin.lower()) for name, pin in args.then]
        result = compare(args.root, args.manifest, args.pin.lower(), later)
        code = int(bool(result["missing"] or result["changed"]))
    except (ValueError, OSError, RuntimeError, OverflowError) as exc:
        reason = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        result, code = dict(error=reason), 2
    print(json.dumps(dict(result, snapshot_only=True, tests_run=0, passed=code == 0)))
    return code


if __name__ == "__main__":
    sys.exit(main())
