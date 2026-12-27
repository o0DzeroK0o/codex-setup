---
name: sop-02-plan
description: "Plan a dependency-aware feature or migration as observable increments with verification and recovery. Use when sequencing matters or several components must agree."
---

# SOP 02 · Plan a change in verifiable increments

Produce an ordered plan whose intermediate results can be observed and whose risks are reviewed before dependent edits.

## Establish the inputs

- Approved outcome and acceptance case IDs
- Current revision, entry point and affected interfaces
- Constraints, dependencies and available test environments

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Decide whether one reproducer and one focused edit already cover the task. If yes, record that single increment and its check.
2. Otherwise turn the ticket into neutral questions about inputs, callers, storage and current failures. Inspect current code before adopting the suggested fix.
3. Trace the user action through affected boundaries. Record paths and symbols, one preferred precedent and any contradictory evidence.
4. Order the smallest observable increments. Give each its prerequisites, files in scope, expected result, test and recovery action. Label simulated dependencies.
5. Review shared contracts and irreversible steps with their owners as required. Hand off only the next unblocked increment. Replan if observed behavior contradicts a dependency.

For large or unfamiliar changes, separate observed constraints from the proposed solution. Compare plausible options against the same acceptance case. Record the deciding trade-off and a failure that would change the choice. Implement the smallest observable slice and check it against the original requirement. For each check, name an incorrect implementation it would catch. If checks share an example, identify any assumption left untested.

For a change that can write data, name the observation that distinguishes a lost response from a lost write. Plan a readback before any retry. For verification tools, include a misleading success signal in the control, such as an expected line followed by an error or a suite that silently skips the required case.

## Verify the deliverable

Ordered implementation plan with a dependency map, observable checks and a recovery path per increment.

- **C1** Every planned increment maps to an approved outcome or an explicit risk reduction.
- **C2** Each dependency has a named producer and a testable handoff. No step relies on an unverified later step.
- **C3** The last check exercises the real integration. Stub results are clearly separated from integration evidence.

**Stop condition** — A required interface or data rule is unresolved, or an increment has no observable result. Resolve it or combine the increment with its first consumer.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
