"""Local SOP 11 exercise. All values are integer cents. No external services."""
import argparse
from record import template, save, assess


def discount(amount, rate):
    # Nonnegative amounts and integer percent rates. Half up to the nearest cent.
    return (amount * rate + 50) // 100


def line_policy(prices, rate):
    return sum(p - discount(p, rate) for p in prices)


def basket_policy(prices, rate):
    return sum(prices) - discount(sum(prices), rate)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", help="Create a new demonstration record without overwriting")
    args = parser.parse_args()
    # Approved fixture outcomes are fixed independently of either function.
    cases = [
        ("rounding", [5, 5], 10, 9),
        ("control", [10, 10], 10, 18),
        ("no-discount", [5, 5], 0, 10),
        ("empty", [], 10, 0),
        ("half-cent", [5], 10, 4),
    ]
    lines = []
    baseline_fails = []
    candidate_fails = []
    for name, prices, rate, expected in cases:
        old = line_policy(prices, rate)
        new = basket_policy(prices, rate)
        line = f"{name}: baseline={old} candidate={new} expected={expected}"
        print(line)
        lines.append(line)
        if old != expected:
            baseline_fails.append(name)
        if new != expected:
            candidate_fails.append(name)
    if baseline_fails != ["rounding"] or candidate_fails:
        print("Fixture: FAIL")
        return 1
    print("Fixture: PASS (5/5 candidate checks, 1 expected baseline failure)")
    if args.record:
        record = template()
        record.update({
            "task": "Exercise PAY-17 on five local fixtures in integer cents.",
            "scope_and_authority": "Demonstration only. Evaluate two supplied pure functions.",
            "baseline": "checkout_demo.py / line_policy",
            "output": "basket_policy and actual observed results: " + " | ".join(lines),
            "disposition": "ACCEPT for this isolated arithmetic exercise only.",
            "limitations": "No real checkout, persistence, browser or receipt was exercised.",
            "next_action": "Check real interfaces separately before any production claim.",
        })
        values = [
            "Synthetic PAY-17: round the total discount once, half up.",
            "Run python checkout_demo.py with the in-memory fixtures in this file.",
            "Compare line_policy and basket_policy, holding all five expected values fixed.",
        ]
        step_notes = [
            "Identified a checkout rounding defect and four unaffected controls.",
            "line_policy failed just the rounding case. " + lines[0],
            "Executed the supplied correction basket_policy with the same inputs. " + lines[0],
            "Exercised all four controls in the same process. " + " | ".join(lines[1:]),
            "Both functions used the same five expected outcomes and no skips. Scope is arithmetic only.",
        ]
        for group, notes in (("inputs", values), ("steps", step_notes)):
            record[group] = dict(zip(record[group], notes))
        for criterion, note in zip(record["checks"], [
            "Expected mismatch on original: " + lines[0],
            "Same fixed expected values: " + " | ".join(lines[:2] + lines[-1:]),
            "Five executed per variant, no skips. " + " | ".join(lines[1:]),
        ]):
            record["checks"][criterion] = {"result": "PASS", "evidence": note}
        if assess(record)[0] != "PASS":
            raise ValueError("Incomplete exercise record")
        save(record, args.record)
        print("Created", args.record)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        raise SystemExit("Exercise error: " + str(exc))
