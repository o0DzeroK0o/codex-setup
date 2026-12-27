# Worked examples · SOP 03

## Structured logging in an email service

**Request** — Find the active rules for the email worker before reusing the logging change.

**Starting state** — An earlier change added request IDs to the order service. The email service handles private recipient addresses.

**Action** — Trace its worker entry point and existing logger. Reuse the correlation-ID pattern and exclude address fields. Run the package’s configured logging test with a synthetic recipient.

**Expected evidence** — The map names the current logger and working directory. A captured event contains the request ID and omits the synthetic email address. Reject the precedent if it copies raw payloads.

## Boundary case

The root command exits successfully after selecting zero tests in the worker. Report the empty selection and find a package-level command before claiming a baseline.

## Skip this workflow

“Write marketing copy about a repository hosting service.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
