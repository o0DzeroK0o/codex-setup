# Worked examples · SOP 04

## Resuming an invoice export

**Request** — Resume the CSV export after a session reset and verify the last documented decision.

**Starting state** — A previous session summarized a CSV export as using local time. The approved contract specifies UTC and the branch has advanced.

**Action** — Reopen the contract, compare the exporter changes, then export a fixture dated 2026-01-01 00:30 at UTC+07:00.

**Expected evidence** — The timestamp is 2025-12-31T17:30:00Z. The corrected handoff cites the UTC rule. A local date of January 1 in the UTC column blocks further rollout.

## Boundary case

The handoff references a deleted fixture. Locate a confirmed replacement or mark the baseline BLOCKED. Recreating the old expected result from memory cannot establish continuity.

## Skip this workflow

“Explain context windows in a general tutorial.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
