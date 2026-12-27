# Worked examples · SOP 12

## Two search fields in a movie app

**Request** — The Add movie test now passes only with another title. Check whether the original user journey still works.

**Starting state** — The header and Add movie dialog both expose a Search field. Searching inside the dialog should add a specific seeded movie.

**Action** — Scope the locator to the dialog, confirm one matching field and search for the original title. Add the result, reload the list and repeat with a nonexistent title.

**Expected evidence** — The original movie appears exactly once after reload. The nonexistent title creates no entry. If autocomplete remains empty for the original title, leave the failure open.

## Boundary case

The target element is correct but the seeded title still does not appear. Keep the original input. Record a product or fixture investigation instead of substituting a different title.

## Skip this workflow

“Explain how CSS specificity works.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
