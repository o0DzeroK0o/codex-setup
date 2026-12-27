# Worked examples · SOP 10

## Release notes synchronization

**Request** — Test a release-notes routine when the same merge event arrives twice.

**Starting state** — A merge event for release 2.4.1 should propose one documentation update. The draft destination is a local fixture.

**Action** — Replay merge event M421, then pass an already updated page and an inaccessible changelog. Repeat M421 after simulating interruption between draft creation and acknowledgement.

**Expected evidence** — Exactly one draft exists across the M421 attempts. The matching page returns no change. The inaccessible changelog records an error and leaves the page untouched.

## Boundary case

A retry arrives after a draft was created but before the event was acknowledged. Locate the existing draft by identity and verify that no second draft is created.

## Skip this workflow

“Manually draft release notes for a single change.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
