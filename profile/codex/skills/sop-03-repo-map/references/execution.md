# Execution notes · Repository guidance

## Decide whether to use this workflow

The repository is unfamiliar, a convention is contested, or a prior change will serve as a model. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

Trace from the invoked command or endpoint to a target symbol and an actual caller. Cite the checked revision and configuration. Confirm an apparent test pass selected cases in the intended package. Keep proposals for durable guidance separate from the report.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-03.json
    python -B "<skill-folder>/scripts/record.py" check run-03.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#03 · OpenAI · 12:30](https://www.youtube.com/watch?v=px7XlbYgk7I&t=750s)
- [#02 · freeCodeCamp.org · 27:12](https://www.youtube.com/watch?v=ajfQWhGQGLE&t=1632s)
- [#08 · codebasics · 27:05](https://www.youtube.com/watch?v=5tvsM6l7TiU&t=1625s)
- [#10 · AAIF Live · 15:20](https://www.youtube.com/watch?v=YwZR6tc7qYg&t=920s)
- [#09 · AI Engineer · 07:00](https://www.youtube.com/watch?v=rmvDxxNubIg&t=420s)
