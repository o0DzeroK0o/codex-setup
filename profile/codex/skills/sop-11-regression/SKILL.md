---
name: sop-11-regression
description: "Apply a test-first workflow to a concrete defect, changed requirement or behavior-preserving refactor. Use when the result needs before-and-after evidence and a nearby unchanged control."
---

# SOP 11 · Reproduce, implement and regression-test a change

Demonstrate the intended behavior while preserving agreed existing behavior.

## Establish the inputs

- Approved cases and unchanged control from a controlling requirement or decision record
- Baseline revision, project test command and isolated fixture
- Allowed change scope and affected neighboring checks

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Classify the task. For a bug, reproduce the reported symptom. For new behavior, write a check from the approved example. For a refactor, capture existing behavior before modifying anything.
2. Run the focused baseline. For a bug or new behavior, verify failure for the expected reason. For a refactor, confirm the characterization checks pass. Record selected and skipped counts.
3. Implement the smallest in-scope change and rerun the same case without changing its expected output. If discovery changes the requirement, reconfirm the policy and acceptance cases.
4. Run the control case and neighboring suite. For behavior exposed through a browser, API or file, inspect that actual output. Refactor only with the checks passing.
5. Review before/after diffs of code and tests. Record the baseline, candidate, executed checks, residual limits and recovery reference. Prepare the change for review through its callers.

Challenge the test with a plausible wrong implementation in an isolated copy. If that implementation passes, add a distinguishing case from the agreed rule. Preserve all original checks. If two fixes sharing the same assumption fail, stop patching and question the premise. Whenever correcting an agent mistake, add a regression check or push the constraint into a static rule so it cannot recur.

## Verify the deliverable

Patch or fixture reference, test command, before/after results, unchanged control and regression evidence.

- **C1** The baseline demonstrates the intended failure or the approved behavior being preserved. Setup errors and unexecuted tests do not qualify.
- **C2** The candidate passes the required behavior and control with the original approved expectations.
- **C3** Affected regression checks pass. The test diff introduces no unexplained skips, weaker assertions or changed fixtures.

**Stop condition** — Reproduction fails for an unrelated reason, a policy is missing or the only green path weakens the check. Report the unresolved observation without declaring a fix.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md). For a local arithmetic exercise only, use [the checkout demonstration](scripts/checkout_demo.py).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
