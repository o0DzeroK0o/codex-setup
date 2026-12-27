"""Create or check a local SOP record. This does not run the underlying workflow."""
import argparse
import json
import os
import sys
import tempfile
import unicodedata
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "run.json"
EXPECTED = "13"


def template():
    with TEMPLATE.open(encoding="utf-8-sig") as f:
        data = json.load(f, object_pairs_hook=read_fields)
    if data.get("sop") != EXPECTED:
        raise ValueError("Template does not match SOP " + EXPECTED)
    return data


def save(record, path):
    """Publish one complete file without replacing any existing destination."""
    path = Path(path)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".sop-", suffix=".tmp", delete=False) as f:
            tmp = Path(f.name)
            json.dump(record, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        # Windows rename rejects existing paths. On POSIX, use exclusive linking
        # because rename could silently replace a concurrent writer's record.
        if os.name == "nt":
            os.rename(tmp, path)
            tmp = None
        else:
            os.link(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def visible_text(value):
    return "".join(c for c in value if unicodedata.category(c) not in {"Cf", "Cc"}).strip()


def populated(value):
    text = visible_text(value)
    return any(unicodedata.category(c)[0] not in "MZC" for c in text) and text.casefold() not in {
        "", "-", "...", "?", "tbd", "todo", "n/a", "pending", "pass", "ok", "done",
        "unknown", "true", "false", "placeholder",
    }


def require_shape(value, template, path="record"):
    if isinstance(template, dict):
        if not isinstance(value, dict) or set(value) != set(template):
            raise ValueError("Missing or changed field names in " + path)
        for key in template:
            require_shape(value[key], template[key], path + "." + key)
    elif not isinstance(value, str):
        raise ValueError("Expected text in " + path)


def assess(record):
    expected = template()
    require_shape(record, expected)
    if record["sop"] != EXPECTED or record["version"] != expected["version"]:
        raise ValueError("Record belongs to another SOP or version")
    missing = []
    for k in ("task", "scope_and_authority", "baseline", "output", "disposition",
              "limitations", "next_action"):
        if not populated(record[k]):
            missing.append(k)
    for group in ("inputs", "steps"):
        for n, key in enumerate(expected[group], 1):
            if not populated(record[group][key]):
                missing.append(f"{group} {n}")
    states = set()
    for n, key in enumerate(expected["checks"], 1):
        check = record["checks"][key]
        status = check["result"]
        if status not in {"PENDING", "PASS", "FAIL", "BLOCKED"}:
            raise ValueError(f"Invalid result for check {n}")
        states.add(status)
        if status == "PENDING" or not populated(check["evidence"]):
            missing.append(f"check {n} result or evidence")
    if "FAIL" in states:
        return "FAIL", 1, missing
    if visible_text(record["blocker"]) or "BLOCKED" in states:
        if not populated(record["blocker"]):
            missing.append("blocker explanation")
        return "BLOCKED", 3, missing
    if missing:
        return "OPEN", 2, missing
    return "PASS", 0, []


def read_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate field in record")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("new", "check"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.action == "new":
        save(template(), args.path)
        print("Created", args.path)
        return 0
    rec = json.loads(args.path.read_text(encoding="utf-8-sig"), object_pairs_hook=read_fields)
    state, code, missing = assess(rec)
    print("Record status:", state)
    if missing:
        print("Missing:", ", ".join(missing))
    print("Checks completeness only. Inspect the actual evidence separately.")
    return code


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        print("Record error:", exc, file=sys.stderr)
        sys.exit(4)
