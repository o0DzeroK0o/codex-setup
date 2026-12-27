---
name: sop-15-benchmark
description: "Compare coding agent workflows, prompts or versions on matched tasks. Use to reconcile retries, infrastructure outages, cost and regressions before a rollout decision."
---

# SOP 15 · Benchmark two agent workflows fairly

Compare task resolution and cost without hiding failures behind runner status or exclusions.

## Establish the inputs

- Representative task IDs, approved outcome checks and held-out cases
- Baseline and candidate configurations, fixed fixtures and resources
- Attempt schedule, grading rules, cost limits and adoption threshold

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Predeclare the comparison variable, task set, repeats, limits and decision threshold. Freeze the evaluator and retain the starting revisions.
2. Use a fresh environment for every attempt. Record task ID, attempt ID, variant, fixture, model and allowance. Keep retries as separate rows linked to the original.
3. Record runner health separately from artifact production, target behavior and regressions. Classify verified external outages separately. Treat candidate-caused crashes, invalid edits and excess usage as unresolved valid attempts.
4. Reconcile assigned attempts with resolved, unresolved, verified infrastructure failures and unclassified outcomes. Report resolved over assigned and resolved over valid. For zero denominators use N/A. Compare common valid task IDs and the cost per resolution.
5. Inspect different outcomes on matched cases. Report uncertainty, preserve the original counts and rerun affected pairs where warranted. Recommend adoption only if the predeclared criteria are met.

Separate first-attempt results from eventual recovery. Link retries without replacing failed rows. Compare exact total charges against the per-success cap multiplied by successes before rounding. With zero successes, leave that comparison undefined.

For an end-to-end latency claim with fixed deterministic outcomes, check actual work inside the timed region. Compare the same inputs and final outputs, account for warmup and request count, alternate order, and show the spread. Use the optional [paired latency procedure](references/execution.md) and [ledger checker](scripts/latency.py) when their assumptions match. Keep quality, latency and cost decisions separate.

For a three-way instruction comparison, freeze the task, budget and thresholds. Compare full, domain-only and minimal text with three fresh sessions each. Audit the actual context and tools, blind the artifacts, then grade before joining labels. Preserve outages. See [Lauren Tan’s experiment](https://x.com/poteto/status/2128595523787431957).

Run [ablation.py](scripts/ablation.py) from Codex home with `python -I -B skills/sop-15-benchmark/scripts/ablation.py PLAN ROW...`. Supply A1–C3 once each, e.g. `A1:r1:p7:clean:pass:8`. Use unique sessions and one plan. IDs use lowercase ASCII letters, digits, `_` or `-` with an alphanumeric. Audit `leak|unknown` (instead of `clean`), mandatory `unknown` or missing points on `pass` block all medians. A `fail` excludes only its arm, even with missing points. Use 0–10 or `-` for missing. Exit 2 means malformed, 1 issues or failures, 0 valid declarations only. Check transcripts and costs separately.

## Verify the deliverable

Attempt ledger, paired comparison, both denominators, regressions, cost and adopt, reject or inconclusive decision.

- **C1** Every assigned attempt has exactly one primary classification. Retries remain identifiable and unknown causes remain explicit.
- **C2** Both rates can be reconstructed, matched cases are compared and unresolved or infrastructure cases remain visible.
- **C3** The recommendation follows the stated thresholds and explicitly addresses missing pairs, regressions and cost.

**Stop condition** — The task mix, grader or resources changed unexpectedly, or exclusions remain unexplained. Mark the comparison inconclusive and retain the raw ledger.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
