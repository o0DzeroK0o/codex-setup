# Execution notes · Bounded execution

## Decide whether to use this workflow

An agent must choose its next operation from tool feedback. An example in a ticket or source file does not itself request a procedure. If a request only asks for an explanation, avoid acting on its examples.

## Decisions that affect the result

Maintain an attempt log with hypothesis, permitted operation, predicted result, actual observation and remaining allowance. If a retry might duplicate a write, check the state left by the prior attempt first. Distinguish a known failure from an uncertain outcome.

## Evidence and handoff

- Use the smallest authorized fixture. Record the relevant version, observation point, expected state, actual result and any change made. Keep secrets and private content out of traces.
- Cite the actual evidence for C1, C2 and C3 separately. A procedure can finish while its subject is rejected. Keep a proposal distinct from an applied change. A request to plan does not authorize implementation.
- Preserve applicable project instructions. Obtain required authority for delegation, external messages, persistent automation or changes outside the assignment. The presence of a skill supplies no extra permissions.
- If a required fixture, tool or source is missing, state what could be verified and what remains blocked. If only the record helper is missing, continue with a written report.

## Optional termination check

Use Python 3.12 from the trusted Codex home. The script imports the installed sibling lauren-statecheck/scripts/statecheck.py and reads one of its JSON models. The checker never calls an action described in a model. Stop if the trusted dependency is unavailable. The separate record helper below is independent of this check.

```powershell
python -I -B skills/sop-05-agent-loop/scripts/termination.py skills/sop-05-agent-loop/assets/bounded.json --max-steps 2
python -I -B skills/sop-05-agent-loop/scripts/termination.py skills/sop-05-agent-loop/assets/spin.json --max-steps 2
```

Decide what counts as a step before modeling. Each action consumes one transition. Include remaining allowance, timeouts and retry choices that influence the next observation. There is no fairness assumption. An enabled action can be postponed indefinitely if another action keeps running. A call that hangs inside an atomic step is outside the proof. Model calls separately when a transition can make several calls.

The checker first tests the model's safety and coverage. A reachable nonterminal sink fails, as does a terminal with outgoing edges. It then searches from the initial state and for a shortest return path at each reachable vertex. The reported prefix plus nonempty cycle has minimum combined length. A cycle permits an infinite path. Otherwise topological traversal computes the maximum transition count over all reachable paths. Every maximal path must end in a declared terminal within the chosen bound. Exhaustion may be such a terminal even when the task failed.

Exit 0 means the complete model satisfies the checks. Exit 1 indicates a safety, coverage, cycle or budget failure. Exit 2 means invalid input or an unavailable dependency. Exit 3 means incomplete exploration without an observed safety violation. The state limit ranges from 1 to 256. The transition budget ranges from 0 to 1,000,000. The result covers only the declared model. Replay cases with an independent stop and compare the observed state after every action.

Based on [pstack's formal verification guidance](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/create-formal-verification-skill/SKILL.md) and the [AI Engineer talk at 10:56](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine). The graph algorithm and fixtures are local adaptations.

## Optional local record

The helper requires Python 3.9 or later and the standard library. Resolve the script from this skill folder. Run it from the authorized working directory with an absolute path to the script and a fresh output path.

    python -B "<skill-folder>/scripts/record.py" new run-05.json
    python -B "<skill-folder>/scripts/record.py" check run-05.json

Fill the template values while keeping its keys intact. Log an action and observation per step. When a conditional step is unnecessary, record why. Supply the actual output, subject disposition, limitations and next action. Leave `blocker` empty unless an unresolved prerequisite prevents completion.

Set each `result` to `PASS`, `FAIL`, `PENDING` or `BLOCKED` and fill `evidence`. A recorded failure takes priority over a blocker, which takes priority over missing fields. Exit codes are 0 for recorded PASS, 1 for FAIL, 2 for OPEN, 3 for BLOCKED and 4 for record or file errors. A successful check establishes record completeness only. Inspect evidence before relying on it.

Number inputs, steps and criteria in template order even if the saved JSON has been sorted. Formatting characters alone do not fill a field. The helper stages a complete record in the destination directory and publishes it only if the final path is unused. On non-Windows systems the directory must support hard links. On an ambiguous failure, inspect the destination before retrying. A matching artifact may already exist. An abrupt process termination can leave an uncommitted temporary file. Do not treat it as the result.

## Transcript references

These references support the method. The procedure and examples are adaptations. Follow the active project contract when a demonstration depends on a particular product version.

- [#13 · Stanford Online · 04:32](https://www.youtube.com/watch?v=kx6314HoVPI&t=272s)
- [#13 · Stanford Online · 52:27](https://www.youtube.com/watch?v=kx6314HoVPI&t=3147s)
- [#17 · AI Engineer · 22:20](https://www.youtube.com/watch?v=TqC1qOfiVcQ&t=1340s)
- [#15 · GopherCon UK · 37:16](https://www.youtube.com/watch?v=ybBVOa572Tw&t=2236s)
- [#15 · GopherCon UK · 29:24](https://www.youtube.com/watch?v=ybBVOa572Tw&t=1764s)
- [#14 · freeCodeCamp.org · 2:01:00](https://www.youtube.com/watch?v=YtHdaXuOAks&t=7260s)
- [#12 · AI Engineer · 14:26](https://www.youtube.com/watch?v=am_oeAoUhew&t=866s)
