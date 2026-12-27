"""Track visual checks by exact file and reference version. No image recognition or approval."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(folder, target=None, source=None, note=None, reject=False):
    graph = json.loads((folder / "image-refs.json").read_text(encoding="utf-8-sig"))
    ledger = folder / "review.json"
    saved = json.loads(ledger.read_text(encoding="utf-8")) if ledger.exists() else {}
    if not isinstance(graph, dict) or not graph or not isinstance(saved, dict):
        raise ValueError("Expected a reference map and review log")
    seen = set()
    for key, deps in graph.items():
        if (not re.fullmatch(r"[A-Za-z0-9_-]+", key) or not isinstance(deps, list)
                or not set(deps) <= seen or len(deps) != len(set(deps))):
            raise ValueError(f"Invalid, circular or unordered references: {key}")
        seen.add(key)
    if target is not None and target not in graph:
        raise ValueError("Unknown image")
    changed = reject or source is not None or note is not None
    if changed and (not target or not (note or "").strip() or (not reject and not (source or "").strip())):
        raise ValueError("Give a target, a visual note and the exact source for a checked image")
    verified = {}

    def check(key):
        if key in verified:
            return verified[key]
        parents = {dep: check(dep) for dep in graph[key]}
        image = folder / "anh" / (key + ".png")
        if not image.is_file() or not image.resolve().is_relative_to(folder.resolve()):
            raise ValueError(f"Missing image: {key}")
        data = image.read_bytes()
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Expected PNG: {key}")
        fingerprint = {"sha256": digest(data), "parents": parents}
        if key == target and changed:
            rejected = saved.get(key, {}).get("rejected", {})
            if fingerprint["sha256"] in rejected:
                raise ValueError(f"Rejected image: {key}. Replace the file before review")
            saved[key] = {**fingerprint, "source": source, "note": note, "rejected": rejected}
        record = saved.get(key, {})
        if not record.get("source") or not record.get("note") or any(
                record.get(k) != v for k, v in fingerprint.items()):
            raise ValueError(f"Review required: {key}")
        verified[key] = digest(json.dumps(record, sort_keys=True).encode())
        return verified[key]

    if reject:
        image = folder / "anh" / (target + ".png")
        if not image.resolve().is_relative_to(folder.resolve()):
            raise ValueError("Invalid image path")
        rejected = saved.get(target, {}).get("rejected", {})
        rejected[digest(image.read_bytes())] = note
        saved[target] = {"rejected": rejected}
    elif target:
        check(target)
    else:
        for name in graph:
            check(name)
    if changed:
        tmp = ledger.with_suffix(".json.tmp")
        with tmp.open("x", encoding="utf-8") as stream:
            json.dump(saved, stream, ensure_ascii=False, indent=2)
        tmp.replace(ledger)
    print(f"REJECTED {target}" if reject else f"REVIEWED {len(verified)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("target", nargs="?")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--source", help="Exact Flow asset title or ID after visual review")
    action.add_argument("--reject", action="store_true")
    parser.add_argument("--note", help="What was checked or why this image failed")
    try:
        verify(**vars(parser.parse_args()))
    except (TypeError, ValueError, OSError) as error:
        sys.exit(f"STOP {error}")
