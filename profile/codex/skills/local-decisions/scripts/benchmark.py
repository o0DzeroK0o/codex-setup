"""Compare fixed keywords and local Laya on the same synthetic data, no network."""
import json
from pathlib import Path
import re
import statistics
import sys
import time

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(SKILL.parent / "vc-17-chon-co-che/scripts"))
from decide import load_model, predict, RUNTIME
from route_eval import evaluate

PATTERNS = {"bug":r"\b(lỗi|sửa|fix|crashes|bị treo)\b",
            "feature":r"\b(bổ sung|tạo thêm|add|implement|cho phép)\b",
            "docs":r"\b(hướng dẫn|tài liệu|manual|readme|document)\b"}


def keyword(s):
    matches = [k for k, p in PATTERNS.items() if re.search(p, s.casefold())]
    return matches[0] if len(matches) == 1 else "other"


def stats(records, key, cutoff):
    rows = [dict(truth=r["truth"], label=r[key], score=r["score"] if key == "label" else 1)
            for r in records if r["truth"] != "other"]
    # In-domain fallback and out-of-domain false accepts are tracked separately.
    for item in rows:
        if item["label"] == "other":
            item["label"] = None
    summary = evaluate(dict(labels=list(PATTERNS), cases=rows), cutoff)
    outside = [r for r in records if r["truth"] == "other"]
    false = sum(r[key] in PATTERNS and cutoff is not None and
                (1 if key == "rule" else r["score"]) >= cutoff for r in outside)
    routed = summary["routed"] + false
    wrong = summary["wrong"] + false
    return dict(total=len(records), routed=routed, wrong=wrong, review=len(records)-routed,
                error=wrong/routed if routed else None, outside_routed=false,
                outside_total=len(outside), in_domain=summary["by_truth"])


def main():
    cases = json.loads((SKILL / "assets/benchmark.json").read_bytes())
    req = json.loads((SKILL / "assets/demo.json").read_bytes())
    if len({s for split in cases.values() for s, _ in split}) != 28:
        raise ValueError("expected 28 unique cases")
    start = time.perf_counter()
    model = load_model(RUNTIME / "model")
    report = dict(load_s=round(time.perf_counter()-start, 3))
    timings = []
    threshold = None
    for name in ("calibration", "holdout"):
        records = []
        for text, truth in cases[name]:
            resp = predict(model, dict(req, texts=[text], threshold=0))
            timings.append(resp["inference_ms"])
            r = resp["results"][0]
            records.append(dict(truth=truth, rule=keyword(text), label=r["label"] if
                                r["decision"] == "suggest" else "other", score=r["score"]))
        if name == "calibration":
            # Predeclared: lowest listed cutoff with no errors and >= 50% coverage.
            for value in (.70, .80, .85, .90, .95, .99):
                cal = stats(records, "label", value)
                if cal["wrong"] == 0 and cal["routed"] >= 6:
                    threshold = value
                    break
        report[name] = dict(threshold=threshold, model=stats(records, "label", threshold),
                            keywords=stats(records, "rule", 1), records=records)
    report.update(median_ms=statistics.median(timings), max_ms=max(timings))
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
