# Execution notes · Incremental planning

## Decide whether to use this workflow

The request spans components, the implementation path is unknown, or a change is hard to reverse. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

For each increment capture the entry point, input, output, owner of each dependency, observation, recovery action and exit condition. Mark a stubbed call explicitly. Require a live integration observation before an integration claim.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-02.json
    python -B "<skill-folder>/scripts/record.py" check run-02.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#09 · AI Engineer · 08:02](https://www.youtube.com/watch?v=rmvDxxNubIg&t=482s)
- [#10 · AAIF Live · 08:49](https://www.youtube.com/watch?v=YwZR6tc7qYg&t=529s)
- [#10 · AAIF Live · 09:11](https://www.youtube.com/watch?v=YwZR6tc7qYg&t=551s)
- [#10 · AAIF Live · 18:26](https://www.youtube.com/watch?v=YwZR6tc7qYg&t=1106s)
- [#10 · AAIF Live · 19:41](https://www.youtube.com/watch?v=YwZR6tc7qYg&t=1181s)
- [#02 · freeCodeCamp.org · 29:07](https://www.youtube.com/watch?v=ajfQWhGQGLE&t=1747s)
- [#07 · Microsoft Developer · 25:08](https://www.youtube.com/watch?v=VfBLlAN5zdQ&t=1508s)

## Choosing the planning depth

[Clip 4](https://www.facebook.com/reel/4736449126671861), 32–57 s, and [Mihail Eric at 33:46–34:54](https://lspace.beehiiv.com/p/cs146s) describe research and a proposal ahead of implementation in larger repositories. Use the current caller and a counterexample to compare options. A local, well-understood edit can stay in one step. This structure adds no new approval requirement.
