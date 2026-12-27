---
name: sop-04-context
description: "Recover working state after a handoff, lost context, a long conversation or stale assumptions. Use for restoring a precise baseline and verifying continuity before resuming edits."
---

# SOP 04 · Recover context without losing decisions

Restore an accurate working state after a long session, broad search or change of task.

## Establish the inputs

- Current task ID and target revision
- Last confirmed decision, supporting source and test result
- Observed context problem and unresolved question

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Record the goal, preserved constraints, changed files, last observed result, open question and next check. Keep references to original evidence.
2. Classify the problem. Start fresh for unrelated work. Summarize a continuing task. Retrieve a narrow file range for excess output. Separate exploration only when the question has a clear boundary and delegation is authorized.
3. For a continuing task, transfer only the handoff and relevant references. Preserve the actual files separately. For an unrelated task, exclude the old instructions and examples.
4. Reopen the cited source and compare the recorded revision with the current one. Inspect any changes since the handoff before editing.
5. Restate the controlling rule and rerun the smallest relevant check. Reconstruct missing facts if the outcome differs. Measure cache savings separately if repeated input cost was the original concern.

When reopening a record, compare stable keys and current template order. A formatter can reorder fields without changing the underlying findings. Recheck the specific item the handoff calls out.

## Verify the deliverable

Compact handoff with a verified current state, the first unresolved question and the next safe action.

- **C1** The active task and revision are explicit, and unrelated task assumptions have been removed.
- **C2** The receiving session can locate the authoritative evidence and state the preserved constraint accurately.
- **C3** A repeated check matches the baseline or a documented change explains the difference before work continues.

**Stop condition** — The revision changed unexpectedly, the handoff contradicts source material, or the last result cannot be reproduced. Preserve edits and investigate before continuing.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
