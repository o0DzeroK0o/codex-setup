---
name: sop-14-evaluator
description: "Design or calibrate a separate evaluator for a long-running agent task. Use for independent grading, known-good and seeded-fault controls, false alarms or reviewer overhead."
---

# SOP 14 · Evaluate a long-running task independently

Check whether a separate evaluator improves defect detection enough to justify its overhead.

## Establish the inputs

- Fixed acceptance criteria, priority and decision owner
- Candidate artifact, known-good control and deliberately flawed fixture
- Independent evaluator arrangement, allowed evidence, revision limit and cost ceiling

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Convert the task into separately observable criteria and identify which checks can run deterministically. Freeze human-owned decisions before evaluation.
2. Give the evaluator the contract and artifacts without the builder’s conclusion. Start with a correct control and a representative seeded fault in an isolated copy.
3. Require a result per criterion with evidence and a reproduction for each failure. Compare against the known control labels and investigate disagreements.
4. Return only verified findings for revision. Recheck the changed and neighboring criteria, stopping at the agreed revision limit or unresolved policy dispute.
5. Compare with a simpler single-review workflow on the same cases. Record additional defects, false alarms, human time and cost. Retain the evaluator only when the agreed thresholds are met.

Calibrate with a plausible wrong result that looks valid, such as a wrong destination that exists. Compare the simple check with the outcome check and report both misses and false alarms, including any limits on reviewer independence.

For subjective comparisons that survive the required behavior checks, use [the two-pass procedure](references/execution.md) and [order.py](scripts/order.py) to hide labels and reverse the options. Keep order-dependent preferences as ties and inspect length bias. Skip this step if the checks already decide the outcome.

## Verify the deliverable

Criterion-level evaluation, control results, unresolved disagreements and recommendation to retain, adjust or remove the evaluator.

- **C1** The contract is fixed and each criterion has a supported verdict or explicitly unresolved status.
- **C2** The control outcomes and any false alarms or missed faults are recorded. A failed calibration cannot support adoption.
- **C3** The recommendation compares like-for-like evidence, stays within the agreed limits and separates workflow quality from candidate acceptance.

**Stop condition** — Criteria drift, the evaluator sees the answer key, a mandatory failure is missed or the review limit is reached. Stop promotion and report the exact gap.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
