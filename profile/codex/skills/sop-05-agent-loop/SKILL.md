---
name: sop-05-agent-loop
description: "Design, run or diagnose a bounded tool-use loop when an agent repeats actions, ignores observations or exhausts its allowance. Focus on progress tests and terminal reasons."
---

# SOP 05 · Run a bounded action and verification loop

Make progress from observed results and terminate with a truthful outcome.

## Establish the inputs

- Target behavior and independent acceptance checks
- Permitted tools, working scope and recovery point
- Run limits, escalation owner and stop conditions

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Capture initial state and run the smallest relevant probe. Define what observation would count as progress or completion.
2. Choose the next operation. Record the hypothesis and predicted result. Check permission, time and remaining allowance before executing.
3. Execute one scoped operation. Capture its arguments with sensitive values removed, status and bounded output. Retain the full evidence by reference if needed.
4. Compare expected and observed state. On failure, identify a changed input, hypothesis or environment before retrying. If none is available, stop.
5. Repeat only while authorized and within limits. On apparent success, run the independent outcome check. Report changed state and terminal reason even if the run stopped early.

After an interrupted write, classify the destination as absent, complete and matching, conflicting, or unreadable. Retry only a confirmed absence within budget. Reconcile a match and stop on the other two states.

For a finite retry model with an agreed transition budget, use [termination.py](scripts/termination.py) with the sibling lauren-statecheck Skill. Check every possible path. A reachable exit can coexist with an infinite retry cycle. Replay the counterexample on a bounded fixture and distinguish a safe stop from task success. See [bounds and assumptions](references/execution.md).

## Verify the deliverable

Action record, before/after state, final verification result and explicit reason for termination.

- **C1** Each operation follows an observation, respects the approved scope and stays within the resource limit.
- **C2** Every retry has a recorded reason and changed condition. Repeated unproductive actions have stopped.
- **C3** The requested result passes its independent check and preserved behavior remains intact. Exhaustion can never count as task success.

**Stop condition** — Permission is missing, a failed action has no new hypothesis, or the limit is exhausted. Preserve progress, give the last useful observation and state the next decision.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
