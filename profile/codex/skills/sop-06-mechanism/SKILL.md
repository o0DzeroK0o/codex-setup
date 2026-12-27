---
name: sop-06-mechanism
description: "Update AI coding SOP Skills from user-supplied videos, transcripts or knowledge, or choose and verify an instruction, Skill, hook, host check or MCP integration. Skip integration for summary-only requests."
---

# SOP 06 · Implement and verify a reusable mechanism

Place a recurring instruction or action in the mechanism that can reliably initiate and verify it.

## When a new source is supplied for the SOP collection

Use [the source update procedure](references/source-updates.md) for AI coding material shared for this collection, including new videos and practical findings. Start with one verifiable claim and the Skill whose decision it changes. If the request is limited to reading, translation or summary, leave the installation unchanged. Use the procedure below for mechanism selection.

## Establish the inputs

- Recurring task, trigger and expected result
- Integration scope and authorization to change it
- Matching fixture, nonmatching fixture and observable log or result

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Name the initiator and consequence of omission. Select guidance for conventions, a skill or command for a repeated procedure, an event hook for automatic handling, or an MCP integration for shared external access.
2. For Model Context Protocol (MCP), distinguish callable tools, host-provided resources and user-selected prompt templates. For a mandatory invariant, select enforcement in the host or CI.
3. Define accepted input, output, permission, timeout and error response. Implement the smallest authorized change in a disposable environment first.
4. Trigger a matching and nonmatching case. Inspect actual invocation, arguments, result and the downstream effect. Test unavailable dependencies with a controlled fixture.
5. Compare expected and actual invocation counts. Record the configuration location, test evidence and how to disable or revert the change.

For event handling, replay a duplicate with a missing acknowledgement and inspect downstream state. For recurring errors, prefer API or type constraints, then static analysis, then runtime or formal verification, then written guidance and review. A hook or CI job runs a check. Verify the trigger separately from the check. Keep human oversight for high-impact actions. For mechanical changes, validate one example first and check a second run for unintended edits.

## Verify the deliverable

Mechanism choice, configuration or proposed patch, invocation evidence, failure behavior and reversal instructions.

- **C1** The selected trigger and permission boundary match the requirement.
- **C2** The positive case produces the intended effect exactly as specified. The negative case produces no unintended invocation or write.
- **C3** The unavailable-dependency case is visible and handled as designed. A mandatory check cannot be silently skipped.

**Stop condition** — The mechanism requires broader permissions than approved, cannot be observed, or has an untested external effect. Limit output to a design and pending check.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
