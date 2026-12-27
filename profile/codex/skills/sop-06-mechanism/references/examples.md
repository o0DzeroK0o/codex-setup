# Worked examples · SOP 06

## Format only changed TypeScript files

**Request** — We configured an edit hook but see no result. Determine whether the hook ran and its result was used.

**Starting state** — A team wants a formatter after edits to TypeScript files. Markdown edits should be ignored.

**Action** — In a disposable copy, edit one unformatted .ts file and one .md file. Inspect the hook log, both diffs and whether the formatter triggers itself. Simulate an unavailable formatter.

**Expected evidence** — The TypeScript file is formatted once, the Markdown file is unchanged and no recursive event occurs. A missing formatter produces a visible failure.

## Boundary case

A server appears in the client but the requested operation has no trace or state change. Record availability only. Check the matching trigger and consumer before reporting success.

## Skip this workflow

“Summarize a document that mentions MCP.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.

## Duplicate submission

Constrain the request identifier in the API. Test a retry after a lost acknowledgement and read back the count. Expect one record for a retry and two for distinct identifiers. For complex interleavings, state the invariant and model limits before considering a formal check. A log showing two tool calls alone cannot settle the stored count.
