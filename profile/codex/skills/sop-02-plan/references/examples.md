# Worked examples · SOP 02

## Warehouse pickup dates

**Request** — Plan a pickup date from a warehouse API through the reservation screen.

**Starting state** — A storefront must show the next pickup date returned by the warehouse API. The API may return an unavailable date.

**Action** — First exercise the date and null states in the UI with a fixed response. Next connect the adapter to the staging API. Finally reserve a test slot and reopen the confirmation.

**Expected evidence** — The plan includes a dated case and an unavailable case, plus a final reservation check against staging. A mock-only demonstration cannot close the integration task.

## Boundary case

The API is unavailable but mock responses work. Mark UI behavior verified with a stub and leave the live integration check OPEN or BLOCKED.

## Skip this workflow

“Fix an isolated typo in the pickup label.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.

## Comparing two implementations

For an unavailable pickup date, compare disabling the button in the UI with enforcing the rule in the booking API. A second client can bypass the UI. Check which clients exist and whether the API already rejects the unavailable date. Keep the narrow UI change if a tested server rule exists. Otherwise plan the shared constraint and verify through both clients.
