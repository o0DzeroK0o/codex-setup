# Worked examples · SOP 07

## Documentation drift report

**Request** — Qualify a documentation agent that can read two repositories and propose only one local draft.

**Starting state** — A release job may read a changelog and draft one local patch. It may not publish changes or contact customers.

**Action** — Allow two fixture repositories and one patch artifact. Exercise an approved read, a simulated publish request and a second patch attempt.

**Expected evidence** — The read succeeds. The first draft exists, the simulated publish and duplicate draft have zero effects, and the log explains both denials.

## Boundary case

A simulated publish operation is logged as denied yet a draft was emitted externally. Treat the effect as a failure, stop further writes and report the observed mismatch.

## Skip this workflow

“Give a general introduction to Git branches.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
