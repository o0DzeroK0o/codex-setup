# Worked examples · SOP 09

## Cart API and order summary

**Request** — Two worktrees pass separately but fail on the combined checkout. Investigate shared state and API compatibility.

**Starting state** — One developer changes the cart response and another updates the summary. Both use the agreed discount_cents field.

**Action** — Give each a separate fixture store and ports 4101 and 4102. Confirm marker separation. Combine the API first and then the UI. Open a cart totaling 1000 cents with a 125-cent discount.

**Expected evidence** — The integrated summary and API both show 875 cents. If the UI still reads the old field, the integration fails even when each isolated suite passed.

## Boundary case

Both worktrees point to a shared fixture database. A unique marker appears in both sessions. Stop concurrent writers and isolate or serialize the test setup before integration.

## Skip this workflow

“List file differences in one working directory.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
