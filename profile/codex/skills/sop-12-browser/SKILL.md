---
name: sop-12-browser
description: "Reproduce a user-visible browser failure or audit a repaired browser test for hidden skips, stale data, locator ambiguity or lost state after reload."
---

# SOP 12 · Reproduce and repair a browser-flow failure

Separate an application defect from a broken locator, stale fixture or misleading test repair.

## Establish the inputs

- Original user actions, expected state and permission to use a test account
- Browser, build, seeded data and clean session
- Existing test, prior result, assertion list and skip status

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Establish the test identity, starting data and browser state. Preserve the original test and capture the initial screen or page state.
2. Replay the exact action. Locate the first mismatch and record the selected control, input, resulting state and any relevant response without retaining sensitive data.
3. Determine whether the wrong element was selected, the fixture is stale, the app violates the rule or the requirement is unclear. Fix only the confirmed cause.
4. Rerun the original input and a nearby control. Where persistence is required, reload or reopen the record in a clean session and compare stored and displayed results.
5. Compare the old and new tests. Check changed selectors, assertions, input values, skipped counts and fixme markers. Retain reproducible evidence of the user-visible outcome.

Record viewport and visibility before changing a selector. If the layout intentionally hides the original control, keep its original viewport test and exercise the alternate route separately. Check the destination's visible identity on navigation and reopen.

## Verify the deliverable

Reproduction steps, diagnosis, test and application diffs, observed outcomes and unresolved scenarios.

- **C1** The result is reproduced from a documented state and the failing layer is evidenced.
- **C2** The original input and control both exercise the intended element and produce the approved result. Required persistence survives reopening.
- **C3** No scenario disappeared or became weaker to make the suite pass. Every prior skip or new exception is accounted for.

**Stop condition** — The test passes only with a different input, weaker assertion or skipped scenario, or expected product behavior is undecided. Preserve the failing case for review.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
