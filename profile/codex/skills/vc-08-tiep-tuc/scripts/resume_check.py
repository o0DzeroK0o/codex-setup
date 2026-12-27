"""Read-only reconciliation of an approved local file plan. No commands or repairs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata

MAX_FILE = 8 * 1024 * 1024
MAX_TOTAL = 64 * 1024 * 1024


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate_key")
    return obj


def digest(value):
    require(type(value) is str and re.fullmatch("[0-9a-f]{64}", value), "digest")


def fields(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()), "schema")


def checked_name(name):
    require(type(name) is str and 0 < len(name) <= 220, "path")
    for part in name.split("/"):
        require(re.fullmatch(r"[\w.-][\w .-]*",part) and not part.endswith((" ", ".")), "path")
        require(not re.fullmatch(r"CON|PRN|AUX|NUL|COM[0-9¹²³]|LPT[0-9¹²³]",
                                 part.split(".")[0].strip(), re.I), "path")
    return unicodedata.normalize("NFC", name).casefold()


def validate(data):
    fields(data, "version anchor files")
    require(type(data["version"]) is int and data["version"] == 1, "version")
    anchor, files = data["anchor"], data["files"]
    fields(anchor, "path sha256")
    digest(anchor["sha256"])
    names = {checked_name(anchor["path"])}
    require(type(files) is dict and 1 <= len(files) <= 128, "inventory")
    for name, item in files.items():
        key = checked_name(name)
        require(key not in names, "duplicate_path")
        names.add(key)
        fields(item, "before after")
        if item["before"] is not None:
            digest(item["before"])
        digest(item["after"])
        require(item["before"] != item["after"], "no_change")
    for key in names:
        parts = key.split("/")
        require(not any("/".join(parts[:i]) in names for i in range(1,len(parts))), "file_as_directory")
    return anchor, files


def signature(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def plain(info):
    require(not stat.S_ISLNK(info.st_mode) and not (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT), "link")


def inspect(root, name, remaining):
    path = root
    parts = name.split("/")
    for index, part in enumerate(parts):
        path /= part
        try:
            info = path.lstat()
        except FileNotFoundError:
            return None, 0
        plain(info)
        if index < len(parts)-1:
            require(stat.S_ISDIR(info.st_mode), "non_directory")
    require(stat.S_ISREG(info.st_mode), "non_file")
    require(info.st_nlink == 1, "link")
    require(info.st_size <= min(MAX_FILE, remaining), "size")
    with path.open("rb") as source:
        raw = source.read(info.st_size+1)
        end = os.fstat(source.fileno())
    require(len(raw) == info.st_size and signature(info) == signature(end) == signature(path.lstat()), "unstable")
    return hashlib.sha256(raw).hexdigest(), len(raw)


def load_plan(manifest, pin):
    digest(pin)
    info = manifest.lstat()
    plain(info)
    require(stat.S_ISREG(info.st_mode), "non_file")
    with manifest.open("rb") as handle:
        raw = handle.read(262145)
    require(0 < len(raw) <= 262144, "size")
    if hashlib.sha256(raw).hexdigest() != pin:
        return None
    return validate(json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique))


def reconcile(root, manifest, pin):
    digest(pin)
    plain(root.lstat())
    require(root.is_dir(), "root")
    plan = load_plan(manifest, pin)
    if plan is None:
        return 1, dict(reason="plan_changed")
    anchor, files = plan
    root = root.resolve(strict=True)
    value, size = inspect(root, anchor["path"], MAX_TOTAL)
    if value != anchor["sha256"]:
        return 1, dict(reason="anchor_mismatch")
    matched, pending, conflicts = [], [], []
    for name, item in sorted(files.items()):
        seen, used = inspect(root, name, MAX_TOTAL-size)
        size += used
        if seen == item["after"]:
            matched.append(name)
        elif seen == item["before"]:
            pending.append(name)
        else:
            conflicts.append(name)
    code = 1 if conflicts else 3 if pending else 0
    return code, dict(matched=matched, pending=pending, conflicts=conflicts, plan_sha256=pin)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--pin", required=True)
    args = parser.parse_args()
    try:
        code, report = reconcile(args.root, args.plan, args.pin)
    except (OSError, ValueError, RuntimeError, OverflowError) as exc:
        reason = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        code, report = 2, dict(error=reason)
    print(json.dumps(dict(report, scope="snapshot_only", executed=False, passed=code == 0)))
    return code


if __name__ == "__main__":
    sys.exit(main())
