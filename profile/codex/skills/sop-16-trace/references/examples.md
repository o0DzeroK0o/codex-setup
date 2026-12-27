# Worked examples · SOP 16

## An assistant reports an empty inventory after a timeout

**Request** — An inventory tool timeout becomes zero stock. Turn the trace into a regression case and test a held-out service failure.

**Starting state** — The trace shows a timed-out lookup was converted into an empty list. A successful empty response should still display zero stock.

**Action** — Replay a synthetic timeout and a successful empty lookup using the same item. Preserve errors as unavailable. Reserve a different item with a service-unavailable response for a separate test.

**Expected evidence** — The timeout and held-out service failure report availability unknown. A successful empty lookup still reports zero. A blanket change that labels all three unknown fails the control.

## Shell evidence after a disconnect

A Codex process exits 0. The reply says local commands were blocked. No shell item exists, so the required comparison remains unverified. A second trace contains a paired snapshot command with exit 1 and the expected changed and missing paths. That trace establishes a reported discrepancy. It does not establish a passing suite. A translation without a shell item needs no command check.

## Boundary case

The reserved example was disclosed during tuning. Label it as development data, replace it with an unseen variation and withhold the generalization claim until that case has run.

## Skip this workflow

“Explain a stack trace without building a regression case.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
