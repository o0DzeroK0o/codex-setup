# Execution notes · Agent benchmarking

## Decide whether to use this workflow

Selecting a prompt, workflow, agent version, tool setup or model for broader use. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

For each variant reconcile assigned = solved + unresolved valid + verified infrastructure failures + unclassified. Valid = solved + unresolved valid. Report solved/valid and solved/assigned. Mark a zero denominator N/A. Preserve retries as separate linked rows and compare common task IDs.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Paired latency for a fixed workload

Use only for deterministic, serial work on one comparable environment. State a decision that could change and freeze the plan, data, output rule, trial count and exclusions first. Reproduce the driver with known-good work and with an error or a missing output. Inspect the actual result. A driver can report success on a fast rejection.

Measure from the caller's start through the last decoded result. Keep process and model startup separate if evaluating a warm process. Use a monotonic clock and counters from the measured interval. Profile separately if the limiting work is unclear. Include normal validation and I/O. Do not mix end-to-end latency with overlapping parallel CPU time or extrapolate from a helper to the whole application.

The local checker expects UTF-8 JSON up to 1 MiB. Supply plan_sha256, input_sha256 and rows in observed order. Each row needs the one-based block, arm (A or B), elapsed_us, work_us (nonoverlapping subset of elapsed time), requests, items, errors and outcome (SHA-256 of the predeclared observable fields in order). Use integer counters. Keep raw results for human inspection. Compare plan and input fingerprints to separately retained references. A matched output digest only establishes equivalence on the fields chosen.

From this Skill folder use Python 3.10+ with appropriate values for the workload.

```powershell
python -I -B scripts/latency.py measurements.json --blocks 6 --items 12 --plan $planHash --input $inputHash --outcome $expectedHash --requests-a 12 --requests-b 1
```

Predeclare 5–1,000 blocks in AB, BA, AB, BA order. Supply request counts if known. Code 1 indicates an invalid comparison such as skipped work or mismatched output. Code 2 indicates invalid input. Code 3 reports an inconclusive difference. Code 0 identifies a lower median only when all pairs agree, ranges do not overlap, and the median gap exceeds the larger range. The percentage uses the A median as denominator. This conservative local rule is not a significance test. Inspect the raw counters, limits and load before reporting. Never choose a workflow solely from this result.

Example from an offline, already loaded Laya process on one machine. Twelve short, synthetic inputs sent in one request took less total time than twelve separate requests in all six matched pairs. The final labels, scores and review decisions were identical. Repeat on the target workload before generalizing. Keep separate requests when the next step depends on an earlier decision. See [regression checks](../tests/test_latency.py) and the [pstack measurement checklist](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/benchmark-checklist/SKILL.md).

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-15.json
    python -B "<skill-folder>/scripts/record.py" check run-15.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#13 · Stanford Online · 40:27](https://www.youtube.com/watch?v=kx6314HoVPI&t=2427s)
- [#28 · LangChain · 08:45](https://www.youtube.com/watch?v=MzlYtN7uPKY&t=525s)
- [#29 · DataTalksClub · 18:24](https://www.youtube.com/watch?v=_FUj6gSHbCU&t=1104s)
- [#29 · DataTalksClub · 36:53](https://www.youtube.com/watch?v=_FUj6gSHbCU&t=2213s)
