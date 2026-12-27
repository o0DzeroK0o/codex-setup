# Worked examples · SOP 01

## Checkout rounding

**Request** — Which discount rule do the two rounding examples actually distinguish?

**Starting state** — A retailer offers 10% off. Two items cost five cents each. Rounding half up on each line yields eight cents payable, while rounding the basket discount once yields nine.

**Action** — Suppose decision PAY-17 selects basket rounding. Write PAY-17-A for [5, 5] cents and PAY-17-B for [10, 10] cents. Check both the checkout total and receipt.

**Expected evidence** — Require 9 and 18 cents respectively. A result of 8 on A fails even if the generated tests are green. Without the decision, return both calculations and stop.

## Boundary case

An owner has approved the rounding mode but left the order of operations open. Record BLOCKED on the policy choice and show the two candidate totals. Do not pick the value returned by the current implementation.

## Skip this workflow

“Format a price label using the already approved amount.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
