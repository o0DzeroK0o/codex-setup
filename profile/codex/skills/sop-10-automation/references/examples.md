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

## Four records can hide six starts

A documentation queue has a pending revision R41 when the subscription begins. Deliver an unrelated X9, R42 twice and R43 for the same document. Reading R44 fails. A weekly report W1 is due even without new activity.

Require records R41, R42, R43 and W1, with R44 recorded separately as a source failure. In this sequential fixture each valid key needs one worker start. Filtering inside the worker yields the same files with six starts. Filtering before dispatch yields four. Ignoring the backlog loses R41. Removing all schedules loses W1. None of those counts measures tokens.

A request to summarize an article about triggers authorizes no scheduling or test run.
