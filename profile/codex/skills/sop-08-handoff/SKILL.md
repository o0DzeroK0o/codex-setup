---
name: sop-08-handoff
description: "Plan or verify a bounded research or review handoff to another agent. Use when independence, authority or context isolation matters. Actual delegation requires separate authorization."
---

# SOP 08 · Delegate a bounded investigation or review

Obtain independent evidence or reduce broad search work without duplicating ownership.

## Establish the inputs

- Authorization to delegate, role and precise question
- Allowed paths, immutable baseline and tool limits
- Return format, completion criterion and planned integration check

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Decide whether one session can answer the question more directly. If delegation lacks authorization, keep the work local and label any self-review accurately.
2. Prepare the worker brief with the question, revision, facts, limits, deliverable and stop condition. Remove the proposed answer when seeking independent judgment.
3. Assign exclusive ownership of any writable paths. Give a reviewer the requirement and artifact without the implementer’s conclusion. Record the worker and task identifiers.
4. Require references to relevant files, contrary evidence, unresolved issues and the narrowest next test. Inspect at least one decisive reference in the parent session.
5. Validate the result against the original acceptance criterion. Resolve contradictions before integration and record whether the additional work improved the decision.

For a local handoff, identify which assertion the recipient can repeat and the exact build and environment it needs. Label the result self-reviewed if the same operator verifies it.

For work spanning several roles, keep one point of contact. Return a failed case through that contact to its owner with the tested revision, expected and observed results, evidence and a control to preserve. Recheck the same cases on the replacement revision. Keep missing evidence separate from a reproduced defect. Stop before another attempt if authority or the shared allowance is missing.

## Verify the deliverable

Bounded brief, worker findings, parent verification and disposition of each unresolved issue.

- **C1** The delegated question, authorization and ownership are explicit and unchanged.
- **C2** The handoff includes verifiable evidence and the parent independently checks a decisive claim.
- **C3** Any contradictory result is resolved or visibly blocked. The conclusion identifies what changed because of the additional review.

**Stop condition** — Ownership overlaps, independence is required but unavailable, or a worker cannot substantiate a claim. Reassign only with permission or perform a clearly labeled local investigation.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
