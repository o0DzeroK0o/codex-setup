# Execution notes · Change review

## Decide whether to use this workflow

An implementation is ready for review or a correction needs independent confirmation. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

Record location, consumer, trigger, expected and observed result, impact and reproduction. Separate confirmed defects from questions. Respect a review-only request. Apply corrections only when separately authorized. Distinguish completion of the review from acceptance of the candidate.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-13.json
    python -B "<skill-folder>/scripts/record.py" check run-13.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#27 · OpenAI · 02:39](https://www.youtube.com/watch?v=HwbSWVg5Ln4&t=159s)
- [#27 · OpenAI · 04:51](https://www.youtube.com/watch?v=HwbSWVg5Ln4&t=291s)
- [#12 · AI Engineer · 37:48](https://www.youtube.com/watch?v=am_oeAoUhew&t=2268s)
- [#12 · AI Engineer · 38:29](https://www.youtube.com/watch?v=am_oeAoUhew&t=2309s)
- [#20 · Cole Medin · 13:26](https://www.youtube.com/watch?v=rFGlJ4oIlhw&t=806s)
- [#11 · The Pragmatic Engineer · 07:34](https://www.youtube.com/watch?v=owmJyKVu5f8&t=454s)

## Independent checks

[Clip 2](https://www.facebook.com/reel/2045314459800877), 47–68 s, and [pstack](https://github.com/cursor/plugins/tree/main/pstack) suggest checking the change independently. Derive a failing input before reading the proposed explanation. If the same reviewer performs both passes, label the result as self-review. Reorder record fields and remove a required piece of evidence to test the record checker separately.
