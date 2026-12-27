# Execution notes · Independent evaluation

## Decide whether to use this workflow

A costly or multi-stage task has ambiguous quality dimensions or repeated omissions. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

Freeze criteria before exposing the outputs. Rate controls blindly where possible. Separate false positives, missed defects and unsupported verdicts. Compare reviewer time, coverage and total cost under matched conditions. Only use an independent agent with authorization.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Two-pass comparisons

Use this only for a remaining judgment call. Perform all mandatory behavior checks first. Predeclare which tasks, outputs, rubric, exclusions and decision threshold apply. Preserve a negative control. For example, if only one output preserves the saved value after reload, use that evidence directly.

Work from this Skill's folder with Python 3.10+. The [sample plan](../assets/order.json) contains synthetic Vietnamese responses. For a real comparison, work on a separate private plan with a fresh random salt of 16–128 characters. Include one entry per distinct trial. Remove model names, file paths, identifiers and clues in the content itself before preparing either view. The script hides metadata only. Never pass the private plan, its pin, the other round or your conclusions to the reviewer.

```powershell
$plan = 'assets/order.json'
$row = python -I -B scripts/order.py freeze $plan
if ($LASTEXITCODE -ne 0) { throw $row }
$pin = ($row | ConvertFrom-Json).pin
python -I -B scripts/order.py present $plan --pin $pin --round 1
python -I -B scripts/order.py present $plan --pin $pin --round 2
```

Keep the pin with the original decision record. Provide only one round at a time in separate clean contexts using the same reviewer settings. Conduct each review in isolation. Use the same criterion across pairs. Record one vote per ticket with fields ticket, pick (A, B or tie), and a short reason citing a visible difference. Combine both arrays into one JSON array in a private votes file. Do not send data or start a model from this script.

```powershell
python -I -B scripts/order.py tally $plan --pin $pin --votes votes.json
```

Inputs are local UTF-8 JSON files up to 1 MiB with up to 256 pairs. Exit 0 indicates the requested processing completed. Exit 1 means a changed plan or absent votes. Exit 2 indicates invalid input, including duplicate tickets. The tally withholds totals for an incomplete run. Treat an inconsistent preference, one tie and one choice, or two identical responses as a tie. Investigate identical_preference and position_flips. The longer answer share uses only stable winners with different answer lengths, counted in Unicode code points. A null ratio has no denominator. A high share is a reason to inspect pairs. It cannot by itself establish bias. Review the reasons, controls and actual outputs before deciding.

In the example, always picking A yields three ties with two flips and one preference between identical answers. Picking the longer text yields one win per side, one tie, and two longer wins out of two. Reproduce the controls with [the local tests](../tests/test_order.py). This offline adaptation of [pstack's evaluation procedure](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/poteto-mode/playbooks/eval.md) does not verify reviewer identity, independence or the quality of the explanations.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-14.json
    python -B "<skill-folder>/scripts/record.py" check run-14.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#21 · AI Engineer · 25:07](https://www.youtube.com/watch?v=mR-WAvEPRwE&t=1507s)
- [#21 · AI Engineer · 32:10](https://www.youtube.com/watch?v=mR-WAvEPRwE&t=1930s)
- [#21 · AI Engineer · 35:44](https://www.youtube.com/watch?v=mR-WAvEPRwE&t=2144s)
- [#02 · freeCodeCamp.org · 1:04:20](https://www.youtube.com/watch?v=ajfQWhGQGLE&t=3860s)
- [#30 · AI Engineer · 1:18:00](https://www.youtube.com/watch?v=Xfl50508LZM&t=4680s)
