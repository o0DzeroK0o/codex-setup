---
name: sop-09-parallel
description: "Prepare or verify parallel changes across authorized worktrees, test services or shared data. Use to diagnose branch interference and check the combined revision."
---

# SOP 09 · Isolate and integrate parallel changes

Combine independent changes without shared-state interference or hidden integration failures.

## Establish the inputs

- Approved work units, owners and baseline revision
- Shared interfaces, isolated work areas, test data and service endpoints
- Merge order, recovery point and combined acceptance suite

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. List every shared dependency, including schemas, queues, generated files and ports. Sequence tasks that require an unsettled shared contract.
2. Use the project’s approved isolated checkouts or worktrees. Assign a test data namespace and distinct service ports to each worker. Capture the common baseline.
3. Write a synthetic marker in each test environment and check that other workers cannot observe it. Verify the active endpoints before concurrent execution.
4. Run each unit’s acceptance checks. Inspect each diff against the common baseline, then combine changes in the stated order on an authorized integration copy.
5. Rebuild and rerun the combined journey. Preserve individual and combined results. Resolve an interaction failure in the integration copy before promoting or removing work areas.

Exercise the shared contract after combining changes. An identifier can resolve to a valid target while still pointing to the wrong record or page. Assert the expected identity at the consumer.

## Verify the deliverable

Isolation map, branch evidence, integration revision and combined test report.

- **C1** Marker and endpoint checks demonstrate data and service isolation.
- **C2** Each unit passes its own checks and the combined revision contains all intended changes without unrelated edits.
- **C3** At least one check crosses the changed boundaries and passes on the combined revision.

**Stop condition** — Isolation fails, ownership overlaps or a shared contract changes. Pause concurrent writes, preserve the work and serialize the dependent tasks.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
