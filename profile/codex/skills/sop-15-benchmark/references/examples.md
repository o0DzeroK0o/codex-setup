# Worked examples · SOP 15

## Choosing a new coding workflow

**Request** — Calculate whether 13 resolutions with four outages justify switching from a 15-of-20 baseline.

**Starting state** — A baseline solves 15 of 20 assignments. A candidate solves 13 of 20 with four independently confirmed runner outages and three unresolved valid attempts.

**Action** — Compute baseline rates of 15/20. For the candidate report 13/16 among valid attempts and 13/20 among all assignments. Find the four missing task pairs before deciding.

**Expected evidence** — The candidate rates are 81.25% and 65%. The baseline is 75% on both measures. Return INCONCLUSIVE pending matched evidence. A higher valid-only rate cannot justify rollout by itself.

## Boundary case

A candidate crashed its own process after an invalid edit. Count it as an unresolved valid attempt. Only verified external failures may be removed from the valid denominator.

## Skip this workflow

“Measure the raw runtime of a single sorting function.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
