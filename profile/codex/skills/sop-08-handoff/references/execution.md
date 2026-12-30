# Execution notes · Agent handoffs

## Decide whether to use this workflow

A distinct research question, tool boundary or independent review can justify a separate worker. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

For independent review provide the target, criteria, allowed evidence and relevant artifacts. Keep the builder’s conclusion out of the initial brief. Require contradictory findings and a check the parent can repeat. Return just the brief when planning is the full request.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Rework and shared limits

Keep a single coordinator accountable for the final reply. Have each finding identify the task, owner, revision, case, observed discrepancy and evidence location. A missing observation calls for the smallest authorized check. A reproduced failure goes back to the owner through the coordinator. Keep completed work intact and identify any evidence invalidated by the fix. On the new revision repeat the failed case and the unchanged control, then test affected consumers. If the same person contributed to the work, label the review accordingly.

Before further work, account for failed attempts and handoffs against the approved shared limit. If a required allowance cannot be verified, leave the affected action pending. If a check fails again without new evidence, report the open case and the assumption that needs testing. Do not infer a team size, a schedule or a permission from a role name.

[Lauren Tan discussing coordination at 25:33–26:40](https://www.youtube.com/watch?v=xZ5TEaleUdg&t=1533s) describes her own setup in an interview with Peter Yang. The English captions are automatic. The return format and budget checks above are local adaptations. [Morty's six-role template](https://x.com/0xMortyx/status/2135845085602558177) is explicitly his own.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-08.json
    python -B "<skill-folder>/scripts/record.py" check run-08.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#19 · Visual Studio Code · 12:26](https://www.youtube.com/watch?v=flpKLkZla2Q&t=746s)
- [#09 · AI Engineer · 06:35](https://www.youtube.com/watch?v=rmvDxxNubIg&t=395s)
- [#01 · Missing Semester · 56:32](https://www.youtube.com/watch?v=sTdz6PZoAnw&t=3392s)
- [#17 · AI Engineer · 1:06:43](https://www.youtube.com/watch?v=TqC1qOfiVcQ&t=4003s)
- [#16 · AI Engineer · 44:05](https://www.youtube.com/watch?v=hUCn9ZnXujQ&t=2645s)
