"""Capture one trusted Python CLI per feature. Audit reads files only and requires a separate pin."""
import argparse
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path.cwd().resolve()
MAX = 262144
FLAGS = {"passed","status","skipped","errors","failed","failures","complete","error","unexpected_successes"}
FLAGS.update({"expected_failures", "blocked", "executed", "scope", "runtime_verified", "expected_exit"})
DIGEST = re.compile("[0-9a-f]{64}")


def demand(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def packed(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(",",":")).encode()


def unique(pairs):
    obj = dict(pairs)
    demand(len(obj)==len(pairs),"duplicate_key")
    return obj


def finite(s):
    value = float(s)
    demand(math.isfinite(value), "not_finite")
    try:
        exact = Decimal(s) == Decimal(repr(value))
    except InvalidOperation as exc:
        raise ValueError("precision") from exc
    demand(exact, "precision")
    return value


def decode(raw):
    demand(0 < len(raw) <= MAX,"size")
    return json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique,parse_constant=finite,parse_float=finite)


def safe(name):
    demand(type(name) is str and 0<len(name)<=220 and "\\" not in name,"path")
    path = ROOT
    for part in name.split("/"):
        demand(re.fullmatch(r"[\w.-][\w .-]*",part) and not part.endswith((" ","."))
               and not re.fullmatch(r"CON|PRN|AUX|NUL|COM\d|LPT\d",part.split(".")[0].strip(),re.I),"path")
        path = path/part
        demand(not path.is_symlink() and not getattr(path,"is_junction",lambda:False)(),"link")
    demand(path.resolve().is_relative_to(ROOT),"outside_root")
    return path


def read(name, limit=MAX):
    path = safe(name)
    demand(path.is_file(),"file_missing")
    with path.open("rb") as f:
        data = f.read(limit+1)
    demand(len(data)<=limit, "large_file")
    return data


def fields(obj, keys):
    demand(type(obj) is dict and set(obj)==set(keys.split()),"schema")


def label(name):
    demand(type(name) is str and re.fullmatch(r"[\w.-]{1,96}",name),"name")


def snapshot(name):
    manifest = read(name)
    plan = decode(manifest)
    fields(plan,"feature revision sources harness cases")
    for key in ("feature","revision"):
        label(plan[key])
    marks = {"map":{name:sha(manifest)},"source":{},"harness":{},"fixture":{},"expect":{},
             "runner":{"script":sha(Path(__file__).read_bytes()),"python":sha(sys.version.encode())}}
    total = 0

    def track(role,path,limit=MAX):
        nonlocal total
        raw = read(path,limit)
        total += len(raw)
        demand(total<=64*1024*1024,"input_budget")
        marks[role][path] = sha(raw)
        return raw

    for key,role in (("sources","source"),("harness","harness")):
        paths = plan[key]
        demand(type(paths) is list and 1<=len(paths)<=64,"inventory")
        for path in paths:
            track(role,path,8*1024*1024)
        demand(len(set(map(str.casefold,paths)))==len(paths),"duplicate_file")
    cases = plan["cases"]
    demand(type(cases) is list and 2<=len(cases)<=32,"cases")
    rules = {}
    for case in cases:
        fields(case,"id fixture expect")
        ident = case["id"]
        label(ident)
        demand(ident not in rules,"duplicate_case")
        track("fixture",case["fixture"])
        rule = decode(track("expect",case["expect"]))
        fields(rule,"exit fields")
        demand(type(rule["exit"]) is int and rule["exit"] in (0,1),"exit")
        target = rule["fields"]
        demand(type(target) is dict and target.keys()-FLAGS,"observation_required")
        rules[ident] = rule
    demand({rule["exit"] for rule in rules.values()}=={0,1},"need_control")
    return plan,marks,rules


def drift(old,new):
    return sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))


def cli_signal(obj):
    checks = obj.get("checks")
    if type(checks) is not list or not checks:
        return None
    if any(type(obj.get(k)) is not int for k in ("expected_exit", "actual_exit")):
        return None
    if any(type(item) is not dict or type(item.get("found")) is not bool for item in checks):
        return None
    if any("mode" in item or "expected_count" in item or "actual_count" in item for item in checks):
        if [item.get("stream") for item in checks] != ["stdout", "stderr"]:
            return None
        for item in checks:
            if item.get("mode") != "exact":
                return None
            want, got = item.get("expected_count"), item.get("actual_count")
            if type(want) is not int or type(got) is not int or min(want, got) < 0:
                return None
            if (item["found"] and want != got) or (not item["found"] and want == got == 0):
                return None
        if not any(item["expected_count"] for item in checks):
            return None
    else:
        if any(item.get("stream") not in ("stdout", "stderr") or
               type(item.get("line")) is not str for item in checks):
            return None
        if not any(item["line"].strip() for item in checks):
            return None
    return obj["expected_exit"] == obj["actual_exit"] and all(item["found"] for item in checks)


def outcome(obj):
    if type(obj) is not dict:
        return None
    if obj.get("executed", True) is not True or obj.get("scope") == "snapshot_only":
        return None
    if "blocked" in obj and obj["blocked"] is not False and (type(obj["blocked"]) is not int or obj["blocked"] != 0):
        return None
    signals = []
    if "passed" in obj:
        if type(obj["passed"]) is not bool:
            return None
        signals.append(obj["passed"])
    if "status" in obj:
        if obj["status"] not in ("passed","failed"):
            return None
        signals.append(obj["status"]=="passed")
    if not signals or len(set(signals))!=1:
        return None
    if obj.get("complete",True) is not True or "error" in obj:
        return None
    for k in ("skipped","errors","unexpected_successes","expected_failures"):
        if k in obj and (type(obj[k]) is not int or obj[k]!=0):
            return None
    if signals[0]:
        for k in ("failed","failures","missing_success","duplicates","violations","missing_targets",
                  "unexercised","unreached_terminals","exceptions","failed_requests","http_errors","console_errors","blocked"):
            if obj.get(k):
                return None
        if "trace" in obj:
            trace = obj["trace"]
            if type(trace) is not dict or trace.get("terminal") is not True or "mismatch_at" in trace:
                return None
        if "successful_ids" in obj or obj.get("scope")=="unittest":
            ids = obj.get("successful_ids")
            count = obj.get("ran")
            if (type(ids) is not list or not ids or any(type(x) is not str or not x for x in ids)
                    or type(count) is not int or count!=len(ids) or count!=len(set(ids))
                    or type(obj.get("expected")) is not int or obj["expected"]!=count):
                return None
    if obj.keys() & {"checks", "expected_exit", "actual_exit"} and cli_signal(obj) is not signals[0]:
        return None
    if "runs" in obj:
        if type(obj["runs"]) is not list or not obj["runs"]:
            return None
        sub = [outcome(child) for child in obj["runs"]]
        if None in sub or all(sub)!=signals[0]:
            return None
    return signals[0]


def execute(driver,args,rule,timeout):
    cmd = [sys.executable,"-I","-B","-X","utf8",str(safe(driver)),*args]
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        proc = subprocess.run(cmd,timeout=timeout,stdin=subprocess.DEVNULL,stdout=out,stderr=err)
        out.seek(0)
        err.seek(0)
        raw = out.read(MAX+1)
        if proc.returncode!=rule["exit"] or err.read(1):
            return None
    try:
        obj = decode(raw)
        if outcome(obj) is not (rule["exit"]==0):
            return None
        for key,expected in rule["fields"].items():
            if key not in obj or packed(obj[key])!=packed(expected):
                return None
    except (ValueError,RecursionError):
        return None
    return dict(exit=proc.returncode,argv_sha256=sha(packed(args)),stdout_sha256=sha(raw),
                fields_sha256=sha(packed(rule["fields"])))


def failure(reason,**info):
    return 1,dict(passed=False,reason=reason,**info)


def capture(a,groups):
    plan,marks,rules = snapshot(a.map)
    target = safe(a.out)
    demand(target.suffix==".json" and target.parent.is_dir() and not target.exists(),"output")
    demand(a.driver in plan["harness"] and a.driver.endswith(".py"),"driver")
    demand(1<=a.timeout<=300,"timeout")
    demand(len(groups)==len(rules),"case_count")
    for group,case in zip(groups,plan["cases"]):
        demand(2<=len(group)<=128 and group[0]==case["id"] and case["fixture"] in group[1:],"case_args")
    results = {}
    for ident,*args in groups:
        current = drift(marks,snapshot(a.map)[1])
        if current:
            return failure("changed_before",stale=current)
        observation = execute(a.driver,args,rules[ident],a.timeout)
        changed = drift(marks,snapshot(a.map)[1])
        if changed:
            return failure("changed_during",stale=changed)
        if not observation:
            return failure("driver_mismatch",case=ident)
        results[ident] = observation
    receipt = dict(version=1,feature=plan["feature"],revision=plan["revision"],driver=a.driver,
                   utc=datetime.now(timezone.utc).isoformat(),marks=marks,results=results)
    data = packed(receipt)+b"\n"
    demand(len(data)<=MAX,"receipt_size")
    # Exclusive publication. A crash may leave an unpinned file, never reuse or overwrite it.
    with safe(a.out).open("xb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
    demand(read(a.out)==data,"receipt_readback")
    return 0,dict(passed=True,scope="capture",pin=sha(data),verified_ids=sorted(results))


def audit(a):
    demand(DIGEST.fullmatch(a.pin),"pin")
    data = read(a.receipt)
    if sha(data)!=a.pin:
        return failure("receipt_changed")
    r = decode(data)
    fields(r,"version feature revision driver utc marks results")
    demand(type(r["version"]) is int and r["version"]==1 and type(r["marks"]) is dict
           and type(r["utc"]) is str and datetime.fromisoformat(r["utc"]).tzinfo is not None,"receipt")
    plan,marks,rules = snapshot(a.map)
    changed = drift(r["marks"],marks)
    if changed:
        return failure("rerun_required",stale=changed)
    if (plan["feature"]!=r["feature"] or plan["revision"]!=r["revision"] or r["driver"] not in plan["harness"]
            or type(r["results"]) is not dict or r["results"].keys()!=rules.keys()):
        return failure("coverage")
    for ident,row in r["results"].items():
        fields(row,"exit stdout_sha256 argv_sha256 fields_sha256")
        if (type(row["exit"]) is not int or row["exit"]!=rules[ident]["exit"]
                or row["fields_sha256"]!=sha(packed(rules[ident]["fields"]))
                or any(type(row[k]) is not str or not DIGEST.fullmatch(row[k]) for k in ("argv_sha256","stdout_sha256"))):
            return failure("case_changed",case=ident)
    return 0,dict(passed=True,scope="snapshot_only",verified_ids=sorted(rules),executed=False,utc=r["utc"])


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    modes = parser.add_subparsers(dest="mode",required=True)
    run = modes.add_parser("capture",allow_abbrev=False,epilog="Append --case ID ARG ... once per case in map order.")
    run.add_argument("map")
    run.add_argument("--driver",required=True)
    run.add_argument("--out",required=True)
    run.add_argument("--timeout",type=int,default=30)
    review = modes.add_parser("audit",allow_abbrev=False)
    review.add_argument("map")
    review.add_argument("receipt")
    review.add_argument("--pin",required=True)
    groups = [[]]
    for token in sys.argv[1:]:
        if token=="--case":
            groups.append([])
        else:
            groups[-1].append(token)
    a = parser.parse_args(groups.pop(0))
    try:
        if a.mode=="audit":
            demand(not groups,"no_cases_in_audit")
            return audit(a)
        return capture(a,groups)
    except (OSError,RuntimeError,ValueError,subprocess.SubprocessError,OverflowError) as e:
        reason = str(e) if type(e) is ValueError and str(e).isidentifier() else type(e).__name__
        return 2,dict(passed=False,error=reason)


if __name__=="__main__":
    status,result = main()
    print(json.dumps(result,ensure_ascii=True))
    sys.exit(status)
