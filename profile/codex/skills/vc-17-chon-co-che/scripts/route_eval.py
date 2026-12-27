"""Measure routing on labeled, non-sensitive fixtures. No inference or external actions."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys


def valid_score(s):
    return type(s) in (int, float) and 0 <= s <= 1


def evaluate(data, threshold):
    if threshold is not None and not valid_score(threshold):
        raise ValueError("threshold must be finite and in [0,1]")
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    labels, rows = data.get("labels"), data.get("cases")
    if not isinstance(labels, list) or not labels or not all(
        isinstance(x, str) and x.strip() == x and x for x in labels
    ) or len(labels) != len(set(labels)):
        raise ValueError("labels must be distinct, non-empty strings")
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a non-empty cases array")
    stats = {label: Counter(total=0, correct=0, missed=0, false_positive=0, review=0) for label in labels}
    review = Counter()
    wrong = 0
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or row.get("truth") not in labels:
            raise ValueError(f"case {i} needs a known ground truth")
        truth, label, score = row["truth"], row.get("label"), row.get("score")
        stats[truth]["total"] += 1
        reason = None
        if label not in labels or not valid_score(score):
            reason = "invalid_prediction"
        elif threshold is None:
            reason = "no_threshold"
        elif score < threshold:
            reason = "below_threshold"
        if reason:
            review[reason] += 1
            stats[truth]["review"] += 1
        elif label == truth:
            stats[truth]["correct"] += 1
        else:
            wrong += 1
            stats[truth]["missed"] += 1
            stats[label]["false_positive"] += 1
    total = len(rows)
    routed = total - sum(review.values())
    return dict(mode="offline", threshold=threshold, total=total, routed=routed, wrong=wrong,
                review=sum(review.values()), reasons=review, by_truth=stats,
                coverage=routed / total, error_among_routed=wrong / routed if routed else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--threshold", type=float, help="Previously chosen cutoff. Omit to defer all.")
    opts = parser.parse_args()
    try:
        data = json.loads(opts.fixture.read_text(encoding="utf-8-sig"))
        result = evaluate(data, opts.threshold)
    except (ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
