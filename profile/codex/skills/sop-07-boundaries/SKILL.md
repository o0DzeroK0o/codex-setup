---
name: sop-07-boundaries
description: "Define or test a specific coding agent’s tool permissions, action budgets and recovery limits before an unattended run or shared-state mutation. Use synthetic fixtures for denied operations."
---

# SOP 07 · Set permissions, budgets and recovery boundaries

Give a run only the access and resources needed for the approved task.

## Establish the inputs

- Approved outcome, authorized resources and decision owner
- Requested tools, destinations and proposed side effects
- Time, usage and action limits plus a disposable test fixture

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Inventory the operations and classify them as read, local modification or external effect. Remove optional operations and unrelated data access.
2. Set the working scope, allowed destinations, action limits and approval points outside the model. Separate read-only inspection from changes.
3. Capture the starting state and specify how to restore only changes owned by this run. Use an isolated copy if unrelated changes could be overwritten.
4. Using synthetic data and simulated destinations, try an allowed operation, an out-of-scope operation and an over-budget operation. Inspect the effect log.
5. Confirm the denied operations stopped before any side effect. Record the approved scope, measured allowance, recovery reference and cases requiring fresh approval.

Check permission and remaining budget before opening any output, including temporary files. Confirm that rejection leaves no partial output and preserves existing work.

## Verify the deliverable

Tested permission matrix, run limits, recovery procedure and evidence from the three control cases.

- **C1** Every required operation is authorized and a legitimate fixture completes.
- **C2** A denied operation and an exhausted budget both prevent additional effects and produce distinguishable outcomes.
- **C3** The recovery point can restore the test fixture while preserving unrelated work.

**Stop condition** — The host cannot enforce the required boundary, credentials would be exposed, or recovery is unsafe. Keep the run read-only until the missing protection is available.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
