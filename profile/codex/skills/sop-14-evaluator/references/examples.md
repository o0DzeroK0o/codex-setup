# Worked examples · SOP 14

## Accessibility review of a booking form

**Request** — Find out whether an independent accessibility evaluator catches lost keyboard focus.

**Starting state** — The booking flow must be completable with a keyboard and restore focus after closing a date picker. The proposed evaluator gets one revision pass.

**Action** — Supply a correct fixture and a variant that loses focus. Ask for the tab sequence, active element and submission result. Compare both to a scripted keyboard check.

**Expected evidence** — The correct fixture passes. The variant fails on focus restoration. If both pass, reject the evaluator for this check even if the candidate looks correct.

## Boundary case

Both the correct and faulty fixtures receive approval. Report the missed defect and withhold adoption even when the evaluation report itself is complete.

## Skip this workflow

“Perform an ordinary single-pass code review.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
