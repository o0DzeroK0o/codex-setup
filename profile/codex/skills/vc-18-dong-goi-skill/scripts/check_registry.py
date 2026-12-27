"""From Codex home, verify specific installed names via skills/list for one trusted project."""
import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import queue
import re
import runpy
import shutil
import subprocess
import sys


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def validate_names(names):
    require(type(names) is list and 1 <= len(names) <= 256
            and all(type(n) is str and re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", n) for n in names)
            and len(names) == len(set(names)), "invalid_names")


def absolute(value):
    require(type(value) is str and "\0" not in value, "invalid_path")
    path = Path(value)
    require(path.is_absolute() and ".." not in path.parts, "invalid_path")
    return path


def entries(data, project):
    require(type(data) is list and len(data) == 1 and type(data[0]) is dict, "invalid_response")
    row = data[0]
    require(absolute(row.get("cwd")) == project, "wrong_project")
    require(row.get("errors") == [], "inventory_errors")
    require(type(row.get("skills")) is list, "invalid_inventory")
    index = defaultdict(list)
    for item in row["skills"]:
        require(type(item) is dict and type(item.get("name")) is str and item["name"].strip()
                and type(item.get("enabled")) is bool, "invalid_entry")
        index[item["name"]].append((absolute(item.get("path")), item["enabled"]))
    return index


def mismatch(expected, hits):
    if not expected.is_file():
        return "missing_file"
    if not hits:
        return "missing"
    if len(hits) != 1:
        return "ambiguous"
    path, enabled = hits[0]
    if path != expected:
        return "wrong_path"
    if not enabled:
        return "disabled"
    return None


def compare(data, project, skills, names):
    validate_names(names)
    index = entries(data, project)
    matched, issues = [], []
    for name in sorted(names):
        reason = mismatch(skills / name / "SKILL.md", index[name])
        if reason:
            issues.append(dict(name=name, reason=reason))
        else:
            matched.append(name)
    return dict(matched=matched, issues=issues)


def skill_section(items):
    require(type(items) is list, "prompt_format")
    sections = []
    for item in items:
        require(type(item) is dict, "prompt_format")
        if item.get("role") != "developer" or item.get("type") != "message":
            continue
        require(type(item.get("content")) is list, "prompt_format")
        for block in item["content"]:
            require(type(block) is dict, "prompt_format")
            if block.get("type") == "input_text":
                value = block.get("text")
                require(type(value) is str, "prompt_format")
                if value.startswith("<skills_instructions>"):
                    sections.append(value.splitlines())
    require(len(sections) == 1, "section_count")
    lines = sections[0]
    require(lines[0] == "<skills_instructions>" and lines[-1] == "</skills_instructions>"
            and lines.count("### Skill roots") == lines.count("### Available skills") == 1, "section_format")
    start = lines.index("### Skill roots")
    end = lines.index("### Available skills")
    require(start < end, "section_order")
    return lines[start+1:end], lines[end+1:-1]


def catalog(items, skills, names):
    validate_names(names)
    mappings, rows = skill_section(items)
    roots, index = {}, defaultdict(list)
    for line in mappings:
        pair = re.fullmatch(r"- \x60(r[0-9]+)\x60 = \x60([^\x60]+)\x60", line)
        require(pair and pair[1] not in roots, "root_alias")
        roots[pair[1]] = absolute(pair[2])
    for line in rows:
        match = re.fullmatch(r"- (\S+): (?:(.+) )?\(file: (r[0-9]+)/(.+/SKILL\.md)\)", line)
        require(match and line.count("(file: ") == 1, "catalog_row")
        name, desc, alias, path = match.groups()
        require(alias in roots and not any(c in path for c in "\\:\0")
                and not {"", ".", ".."}.intersection(path.split("/")), "catalog_path")
        index[name].append((roots[alias] / path, bool(desc and desc.strip())))
    result = dict(matched=[], issues=[], described=[])
    for name in sorted(names):
        hits = index[name]
        if len(hits) != 1:
            result["issues"].append(dict(name=name, reason="ambiguous" if hits else "missing"))
        elif hits[0][0] != skills / name / "SKILL.md":
            result["issues"].append(dict(name=name, reason="wrong_path"))
        else:
            result["matched"].append(name)
            if hits[0][1]:
                result["described"].append(name)
    return result


def preview_catalog(binary, project, skills, names):
    raw = subprocess.check_output([binary, "debug", "prompt-input", "local_discovery_sample"],
                                  cwd=project, timeout=40, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    require(len(raw) <= 8*1024*1024, "prompt_size")
    return catalog(json.loads(raw), skills, names)


def inspect(cli, project, names, preview=False):
    validate_names(names)
    project = project.resolve(strict=True)
    skills = Path.cwd() / "skills"
    require(project.is_dir() and skills.is_dir(), "directory")
    binary = shutil.which(cli)
    require(binary and Path(binary).is_absolute(), "missing_cli")
    version = subprocess.check_output([binary, "--version"], timeout=10, stdin=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL).decode().strip()
    require(re.fullmatch(r"codex-cli [0-9][0-9A-Za-z.+-]{0,80}", version), "cli_version")
    connection = runpy.run_path(str(Path(__file__).with_name("probe_loading.py")))["connection"]
    with connection(binary, Path.cwd(), os.environ, cwd=project) as client:
        client.request("initialize", clientInfo=dict(name="skill_registry_check", version="1"))
        client.request("initialized")
        result = client.request("skills/list", cwds=[str(project)], forceReload=True)
        require(type(result) is dict, "invalid_response")
        report = compare(result.get("data"), project, skills, names)
    if preview:
        report["preview"] = None if report["issues"] else preview_catalog(binary, project, skills, names)
    return dict(report, cli=version, project=str(project), requested=len(names))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project", type=Path, required=True, help="Trusted cwd to check")
    parser.add_argument("--cli", choices=("codex.exe", "codex.cmd"), default="codex.exe")
    parser.add_argument("--preview", action="store_true", help="Also require names in debug prompt-input")
    parser.add_argument("names", nargs="+", help="Explicit names expected under ./skills")
    args = parser.parse_args()
    try:
        report = inspect(args.cli, args.project, args.names, args.preview)
        code = int(bool(report["issues"] or (args.preview and report["preview"]["issues"])))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, queue.Empty, subprocess.SubprocessError) as exc:
        reason = str(exc) if type(exc) is ValueError and str(exc).isidentifier() else type(exc).__name__
        report, code = dict(error=reason), 2
    print(json.dumps(dict(report, passed=code == 0, scope="skills/list", attachment_verified=False,
                          implicit_selection_verified=False, execution_verified=False)))
    return code


if __name__ == "__main__":
    sys.exit(main())
