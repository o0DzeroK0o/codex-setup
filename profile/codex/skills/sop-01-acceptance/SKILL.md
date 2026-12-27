---
name: sop-01-acceptance
description: "Define acceptance criteria when competing business rules produce different outcomes. Use for policy ambiguity, boundary examples or missing decision authority before coding."
---

# SOP 01 · Set the acceptance rule

Convert an ambiguous request into expected behavior that someone other than the implementer can verify.

## Establish the inputs

- Request and affected user journey
- Authoritative specification or named decision owner
- Representative input and behavior that must stay unchanged

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Write the actor, starting state, action and visible result. List every unresolved choice that can change that result.
2. Find the controlling requirement and record its version or decision reference. Separate agreed rules from assumptions.
3. Construct one input on which the competing rules disagree. Calculate each outcome independently of the current implementation.
4. Ask the decision owner only about unresolved differences. Record the selected outcome, an edge case and one unchanged control.
5. Write each approved case as Given / When / Then. Give each a stable ID and identify where to observe it. Use these cases as the independent expectations for subsequent testing.

Check each policy dimension separately. A case that distinguishes the aggregation stage can still leave the rounding mode untested. Include a tie and state which amount is rounded.

## Verify the deliverable

Decision record and acceptance cases with IDs, inputs, expected outputs, observation points and authority.

- **C1** The chosen rule cites a decision or specification that applies to this request.
- **C2** At least one case rejects the competing interpretation and a separate control preserves existing behavior.
- **C3** Every case has a measurable expected result and an observation point. No consequential choice remains implicit.

**Stop condition** — An owner is missing, authoritative requirements conflict, or the expected answer comes only from the candidate code. Record the alternatives and block implementation of that rule.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
