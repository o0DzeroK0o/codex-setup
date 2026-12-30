# Execution notes · Automation qualification

## Decide whether to use this workflow

A recurring action has a stable trigger, an authoritative source and an accountable reviewer. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

Keep event identity separate from target state. Check the result already present at the destination before retrying. A no-op requires readable, matching input. Preserve failures and define how the owner can disable future runs.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-10.json
    python -B "<skill-folder>/scripts/record.py" check run-10.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#22 · Claude · 14:50](https://www.youtube.com/watch?v=eSP7PLTXNy8&t=890s)
- [#22 · Claude · 16:09](https://www.youtube.com/watch?v=eSP7PLTXNy8&t=969s)
- [#23 · GitHub · 04:58](https://www.youtube.com/watch?v=XisVQoz5grw&t=298s)
- [#23 · GitHub · 05:03](https://www.youtube.com/watch?v=XisVQoz5grw&t=303s)

## Moving a poll to an event trigger

- List the required outputs and their deadlines independently of the event stream. Retain time-based work that remains due on a quiet day. When events may be missing, define how to reconcile with the source before the deadline.
- At the transition, check outstanding items before the cutoff and new activity across it. Filter on reliable fields before dispatch. Replay an overlapping delivery, an unrelated item and a new revision of the same object. Route incomplete input to reconciliation. A read failure must stay visible.
- Inspect the invocation log as well as the destination. A worker that discards irrelevant events after startup can leave perfect outputs while wasting calls. Compare matched work, time windows and deadlines. Measure tokens including classification and retries. If a total is missing or the baseline is zero, the percentage reduction is unknown.

[Lauren Tan on filtering](https://x.com/poteto/status/2116580481236115933) and the [Grok Bot trigger reference](https://docs.grok.com/grok-bot/routine-triggers) motivate this exercise. The latter covers new activity only. A [test run can perform real actions](https://docs.grok.com/grok-bot/skills-routines-and-automations#test-before-enabling), so use a disposable destination and authorized inputs. [Grok Bot’s HR example](https://x.com/bot/status/2127825511091179534) reports 285 daily checks, 12 runs on new mail and a 94% token reduction. These figures do not establish savings for other tasks.
