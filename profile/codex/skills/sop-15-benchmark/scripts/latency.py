"""Screen a predeclared AB/BA latency ledger for errors and missing work. No subprocesses."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from statistics import median
import sys


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    data=dict(pairs)
    need(len(data)==len(pairs),"duplicate_key")
    return data


def reject(_):
    raise ValueError("non_finite")


def fingerprint(s):
    return type(s) is str and re.fullmatch("[0-9a-f]{64}",s)


def stats(rows):
    durations=[row["elapsed_us"] for row in rows]
    return dict(median_us=median(durations),min_us=min(durations),max_us=max(durations),
                range_us=max(durations)-min(durations),requests=sum(row["requests"] for row in rows),
                total_items=sum(row["items"] for row in rows),
                median_work_us=median(row["work_us"] for row in rows))


def screen(data,options):
    need(type(data) is dict and type(data.get("rows")) is list,"ledger")
    if data.get("plan_sha256")!=options.plan or data.get("input_sha256")!=options.input:
        return 1,dict(error="provenance")
    if data.get("expected",options.outcome)!=options.outcome:
        return 1,dict(error="reference_changed")
    rows=data["rows"]
    if len(rows)!=2*options.blocks:
        return 1,dict(error="missing_or_extra",actual=len(rows),expected=2*options.blocks)
    by_arm={"A":[],"B":[]}
    counters=("elapsed_us","work_us","items","block","requests","errors")
    for i,row in enumerate(rows):
        need(type(row) is dict and all(type(row.get(k)) is int for k in counters),"counter")
        need(all(abs(row[k])<=2**52 for k in counters),"bounds")
        arm="ABBA"[i%4]
        if row.get("arm")!=arm or row["block"]!=1+i//2:
            return 1,dict(error="schedule",row=i+1)
        expected=options.requests_a if arm=="A" else options.requests_b
        if (row["items"]!=options.items or row["requests"]<=0 or row["errors"]!=0
                or not 0<row["work_us"]<=row["elapsed_us"] or row.get("outcome")!=options.outcome
                or expected is not None and row["requests"]!=expected):
            return 1,dict(error="work_mismatch",row=i+1)
        by_arm[arm].append(row)
    counts=Counter(A=0,B=0,tie=0)
    for first,second in zip(by_arm["A"],by_arm["B"]):
        a,b=first["elapsed_us"],second["elapsed_us"]
        counts["tie" if a==b else "A" if a<b else "B"]+=1
    metrics={k:stats(v) for k,v in by_arm.items()}
    a,b=metrics["A"],metrics["B"]
    gap=a["median_us"]-b["median_us"]
    winner="B" if gap>0 else "A"
    separated=a["max_us"]<b["min_us"] or b["max_us"]<a["min_us"]
    clear=separated and counts[winner]==options.blocks and abs(gap)>max(a["range_us"],b["range_us"])
    report=dict(blocks=options.blocks,counts=counts,metrics=metrics,median_gap_us=gap,
                lower_latency=winner if clear else None,scope="declared_ledger")
    if clear:
        report["reduction_pct"]=round(100*gap/a["median_us"],6)
    return (0 if clear else 3),report


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("ledger",type=Path)
    for name in ("blocks","items"):
        parser.add_argument("--"+name,required=True,type=int)
    for name in ("plan","input","outcome"):
        parser.add_argument("--"+name,required=True)
    for name in ("requests-a","requests-b"):
        parser.add_argument("--"+name,type=int)
    args=parser.parse_args()
    try:
        need(5<=args.blocks<=1000 and 1<=args.items<=10**9,"bounds")
        need(all(v is None or v>0 for v in (args.requests_a,args.requests_b)),"request_budget")
        need(all(map(fingerprint,(args.plan,args.input,args.outcome))),"sha256")
        with args.ledger.open("rb") as f:
            raw=f.read(2**20+1)
        need(len(raw)<=2**20,"size")
        data=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique,parse_constant=reject)
        return screen(data,args)
    except (ValueError,OSError,RecursionError) as e:
        reason=str(e) if type(e) is ValueError and str(e).isidentifier() else type(e).__name__
        return 2,dict(error=reason)


if __name__=="__main__":
    status,report=main()
    print(json.dumps(dict(report,adoption_decided=False),allow_nan=False))
    sys.exit(status)
