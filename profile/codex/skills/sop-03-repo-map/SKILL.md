---
name: sop-03-repo-map
description: "Map the instructions, commands, caller and current precedent for a particular repository path. Use for onboarding to a package or verifying a reference commit before reusing it."
---

# SOP 03 · Establish trustworthy repository guidance

Identify the live constraints, precedent and commands an agent needs without importing obsolete conventions.

## Establish the inputs

- Target path and baseline revision
- Applicable project instructions and task constraints
- Candidate precedent, package manifest and relevant CI configuration

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Read the applicable guidance from the project root to the target directory. Record its scope and identify anything that conflicts with the assignment.
2. Locate the relevant entry point and one current caller. Compare the proposed precedent with both current code and the target package configuration.
3. Find the supported build, test or lint command in the project. Record its working directory, prerequisites and any side effects.
4. Run the smallest authorized check and verify that it exercised the intended package and selected cases. Capture the outcome, including existing failures.
5. Produce a short map of confirmed constraints, links, commands and exceptions. Edit persistent project instructions only if the task expressly includes that change.

Follow an artifact through its writer and its actual reader. Check how the consumer maps identifiers after export or reformatting, especially when a legacy reader shares the schema.

For a feature change, trace the affected user or data flow through relevant entry points, dependencies and tests. Compare any existing map with the current implementation; record unknowns rather than assuming the map is complete.

## Verify the deliverable

Revision-specific repository map with applicable rules, accepted or rejected precedent, runnable check and baseline outcome.

- **C1** Each retained rule has a source path and scope. Volatile facts identify the revision checked.
- **C2** The chosen precedent fits the current caller, or the map explains why it was rejected.
- **C3** The baseline check reaches the intended package and reports the selected case count or equivalent evidence.

**Stop condition** — Rules disagree in a way that changes the task, no supported check is discoverable, or the only available command would affect a live system. Identify the smallest missing prerequisite.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
