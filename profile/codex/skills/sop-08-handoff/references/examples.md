# Worked examples · SOP 08

## Order cancellation review

**Request** — Design a read-only second review for retry handling and define the evidence the reviewer must return.

**Starting state** — A proposed patch prevents duplicate cancellation emails. An authorized reviewer has read-only access to the worker and its tests.

**Action** — Ask which paths can enqueue a second email. Require concrete callers and a retry fixture. Reopen the cited handler and replay one duplicate event locally.

**Expected evidence** — Accept the finding when the duplicate event reproduces a second enqueue and the reviewer identifies the path. A bare claim that retries are safe is insufficient.

## Boundary case

Only a self-review is available. Label it as such. If independence is a required criterion, keep that criterion BLOCKED. Never launch an additional worker solely because this skill was loaded.

## Returning a failed case

The coordinator gives the reviewer case C7, a duplicate delivery, and control C8, two distinct deliveries. In build R1 the reviewer finds two receipts for C7 instead of one. Return C7, R1, both counts, the receipt location and C8 to the coordinator. The original owner handles the correction within the approved scope. On R2 verify one receipt for C7 and two for C8. A single receipt for both cases would hide a dropped delivery.

An R1 screenshot cannot establish R2 behavior. If the shared allowance is exhausted, record the open checks without starting a new attempt. A handoff record can be complete while acceptance remains blocked.

## Skip this workflow

“Implement a single local rename with no delegation.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
