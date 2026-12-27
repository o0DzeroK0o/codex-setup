# Execution notes · Trace regression cases

## Decide whether to use this workflow

A trace shows an incorrect outcome, an unnecessary tool action or an evaluation disagreement. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

Separate the first incorrect observation from later symptoms. Change one factor at a time. Keep examples used for tuning outside the held-out set. For subjective checks use independent human labels and inspect disputes. Assert a particular tool only where the task requires that tool.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Command evidence

Use a trusted local recording of a single `codex exec --json` turn, up to 4 MiB of UTF-8 JSONL. Save the runner exit code and the file SHA-256 separately at capture. Review the exact command including its shell wrapper and the expected output against the task. Pin SHA-256 of the UTF-8 bytes of the decoded `command` and `aggregated_output` fields, including all line endings. Keep those expectations outside the trace. Never run commands copied from a log. Do not publish raw recordings.

From Codex home, run the following with those five values after the filename.

    python -I -B skills/sop-16-trace/scripts/command_trace.py FILE TRACE_SHA256 CODEX_EXIT COMMAND_SHA256 EXPECTED_EXIT OUTPUT_SHA256

Use lowercase hex digests. Exit 0 confirms a single matching start and completion with the expected command exit and output in the pinned trace. Review every other command, especially when `nonzero_count` is positive. Exit 1 means inconclusive or mismatched evidence. Exit 2 means unreadable or malformed input. This version accepts only completed agent messages and paired shell events. A reconnect, repeated target or another tool needs separate review. A log cannot authenticate itself, prove an external change or establish which instruction caused a tool call.

See the [Codex event stream](https://developers.openai.com/codex/noninteractive/), [Lauren Tan on checking actual reads](https://x.com/poteto/status/2128595523787431957), [pstack evaluation](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/eval.md) and [Syntax at 25:27](https://www.youtube.com/watch?v=oUxt3qG3QvE&t=1527s). The specific check is local to this workflow.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-16.json
    python -B "<skill-folder>/scripts/record.py" check run-16.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#24 · Google Cloud Tech · 12:10](https://www.youtube.com/watch?v=YXOipluh87g&t=730s)
- [#21 · AI Engineer · 33:22](https://www.youtube.com/watch?v=mR-WAvEPRwE&t=2002s)
- [#30 · AI Engineer · 38:24](https://www.youtube.com/watch?v=Xfl50508LZM&t=2304s)
- [#30 · AI Engineer · 53:41](https://www.youtube.com/watch?v=Xfl50508LZM&t=3221s)
- [#30 · AI Engineer · 18:11](https://www.youtube.com/watch?v=Xfl50508LZM&t=1091s)
- [#30 · AI Engineer · 1:21:37](https://www.youtube.com/watch?v=Xfl50508LZM&t=4897s)
- [#30 · AI Engineer · 1:23:36](https://www.youtube.com/watch?v=Xfl50508LZM&t=5016s)
