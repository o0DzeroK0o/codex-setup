# Execution notes · Skills, hooks and MCP

## Decide whether to use this workflow

A repeated procedure is missed, a hook appears inactive, or an external capability is needed. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

Choose a reusable procedure for deliberate invocation, a hook for event handling, and host enforcement for an invariant. With MCP distinguish tool requests, attached resources and selected prompt templates. Verify the downstream consumer observed the result.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-06.json
    python -B "<skill-folder>/scripts/record.py" check run-06.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#18 · AI Engineer · 10:26](https://www.youtube.com/watch?v=kQmXtrmQ5Zg&t=626s)
- [#18 · AI Engineer · 14:57](https://www.youtube.com/watch?v=kQmXtrmQ5Zg&t=897s)
- [#18 · AI Engineer · 12:57](https://www.youtube.com/watch?v=kQmXtrmQ5Zg&t=777s)
- [#18 · AI Engineer · 1:09:45](https://www.youtube.com/watch?v=kQmXtrmQ5Zg&t=4185s)
- [#19 · Visual Studio Code · 08:00](https://www.youtube.com/watch?v=flpKLkZla2Q&t=480s)
- [#19 · Visual Studio Code · 17:02](https://www.youtube.com/watch?v=flpKLkZla2Q&t=1022s)
- [#19 · Visual Studio Code · 17:39](https://www.youtube.com/watch?v=flpKLkZla2Q&t=1059s)
- [#05 · Visual Studio Code · 16:25](https://www.youtube.com/watch?v=5NxGqnTazR8&t=985s)
- [#02 · freeCodeCamp.org · 37:58](https://www.youtube.com/watch?v=ajfQWhGQGLE&t=2278s)
- [#08 · codebasics · 32:20](https://www.youtube.com/watch?v=5tvsM6l7TiU&t=1940s)

## Locating a recurring constraint

[Lauren Tan at AI Engineer](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine), 02:07–02:43, separates static analysis, verification and written guidance. [Clip 1](https://www.facebook.com/reel/29548185434811449), 33–54 s, shows one host's hook. Compare [Codex hook coverage](https://developers.openai.com/codex/hooks/) for the installed version before relying on an event. A post-action signal alone cannot prevent an earlier write.
