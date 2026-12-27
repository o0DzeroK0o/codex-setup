---
name: sop-13-review
description: "Review a code change, diff or pull request for caller impact, regression risk and lost test coverage. Use to produce an evidence-backed disposition without silently editing the patch."
---

# SOP 13 · Review the change through its callers

Identify consequential defects and make an evidence-based release recommendation.

## Establish the inputs

- Base and candidate revisions, diff and applicable review rules
- Approved outcomes, caller map and recent check results
- Review scope, known risks and independent reviewer access if required

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Read the requirement before the author’s explanation. Inspect the actual diff, affected tests and any configuration or data changes.
2. Follow each changed interface to a real caller. Identify a failure scenario, an important control and any changed defaults or error paths.
3. Reproduce suspected defects against the candidate and compare with the base. Record the trigger, path or symbol, expected result, observed outcome and impact.
4. Inspect modified test expectations and skipped cases. Separate substantiated defects from open questions. Request the specific correction or missing evidence.
5. For a corrected candidate, rerun the original reproducer and caller checks. Issue a disposition of ACCEPT, CHANGES_REQUIRED or BLOCKED with supporting evidence.

Read runnable evidence first. Match the tested revision, fixtures and actual test selection to the patch. Rerun affected paths after changes. Map callers for large diffs. Include deleted tests and changed expectations even when the assertion count stays constant. Challenge a consequential claim with a counterexample derived from the requirement. Preserve valid rationale while checking stale comments, hidden errors and complexity. Keep human review for infrastructure, database and deployment changes.

If a feature has a `lauren-evidence` receipt, use its read-only audit with the independently retained pin. Compare listed files and case IDs with the actual change. A match covers only declared inputs. Report omitted dependencies and unverified runtime behavior separately. Never regenerate the expected pin from a disputed receipt.

## Verify the deliverable

Review report with scope, finding references, caller impact, unresolved limitations and disposition.

- **C1** Each changed interface has a traced consumer or documented evidence that it has none.
- **C2** Each defect has a reproducible observation or directly verifiable code path. Speculation is labeled separately.
- **C3** The disposition follows the evidence. ACCEPT requires all mandatory checks and no unresolved blocking finding.

**Stop condition** — An essential caller is inaccessible, a required check is missing or independence cannot be achieved. Issue BLOCKED. A completed review may correctly reject the patch.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
