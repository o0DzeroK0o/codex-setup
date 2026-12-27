# Worked examples · SOP 11

## Checkout discount regression

**Request** — A checkout rounds each line instead of the basket. Reproduce and fix it while preserving the control cases.

**Starting state** — Decision PAY-17 requires 10% off the basket, rounded half up once. Use cents and inputs [5, 5] and [10, 10].

**Action** — From this skill folder run `python -B scripts/checkout_demo.py`. The demonstration checks the line-rounding baseline and basket-rounding candidate against fixed examples, plus no-discount and empty-basket controls.

**Expected evidence** — The first case moves from 8 to 9 cents. The second stays at 18. For a single 5-cent item, a 10% discount is half a cent. Round the discount to 1 cent and charge 4 cents. Truncation would charge 5. All five candidate checks must pass. This demonstrates the fixture only. A production checkout also requires UI and receipt evidence.

## Boundary case

A test turns green after the expected value is copied from the current implementation. Restore the independent expected result and reproduce the mismatch before accepting a correction.

## Skip this workflow

“Discuss the history of test-driven development.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.

## Reproduce the arithmetic locally

Run from the skill folder, or pass the absolute path to the exercise. The default invocation writes no record.

    python -B scripts/checkout_demo.py

Expect one mismatch under the baseline, five matching candidate cases and exit code 0. Add `--record` followed by a fresh output path in the task workspace to save the observed exercise. This tests the supplied pure functions only.
