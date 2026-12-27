---
name: sop-16-trace
description: "Analyze an agent execution trace to isolate the earliest causal error and turn it into a regression fixture with a passing control and a held-out variation."
---

# SOP 16 · Turn an observed failure into a regression case

Capture the earliest causal error and test a corrective change against both known and unseen cases.

## Establish the inputs

- Redacted trace, observed failure and authoritative expected result
- Reproducible starting state, tool outcomes and relevant versions
- Passing control, held-out variation and objective check or independently labeled rubric

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Read events in order. Identify the earliest unsupported decision or missing observation and the later symptom it may explain. Record at least one competing explanation.
2. Create a minimal fixture that reproduces the symptom. Change one factor at a time to test causality. Keep a nearby passing control.
3. Define an executable outcome check when possible. If judgment is unavoidable, specify the rubric, obtain independent labels and investigate disagreements. Assert a tool call only when use of that tool is part of the requirement.
4. Change the smallest relevant instruction, tool response, code path or guard. Replay the original, the control and the reserved variation without changing the expected answers.
5. Record the result for each case, preserve the regression fixture and note residual uncertainty. Retain an inconclusive case for investigation rather than treating an unexplained pass as proof.

Trace the earliest decision that changes the verdict. Vary one factor, such as when a value is rounded. Hold the observation point fixed, and distinguish a reserved case from a rerun of a known failure.

For a required shell command in one saved Codex CLI turn, use [command_trace.py](scripts/command_trace.py) with [reviewed expectations](references/execution.md#command-evidence). Check the effect separately. A missing or interrupted trace leaves execution unverified.

## Verify the deliverable

Failure analysis with trace references, minimized regression case, corrective change and before/after evaluation table.

- **C1** The original failure reproduces and an intervention distinguishes the leading explanation from a plausible alternative.
- **C2** The corrected workflow passes the original and control cases with independently established expectations.
- **C3** A previously unseen variation is evaluated separately. Remaining errors or rubric disagreements are disclosed before any generalization.

**Stop condition** — The trace is incomplete, the old failure cannot be reproduced, or the held-out example was used for tuning. Mark the causal claim unresolved and specify the missing observation or replacement case.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
