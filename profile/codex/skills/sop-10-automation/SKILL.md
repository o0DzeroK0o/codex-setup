---
name: sop-10-automation
description: "Qualify a recurring or event-driven agent workflow with dry runs, idempotency, no-op and interrupted-write tests. Use before enabling a schedule or unattended automation."
---

# SOP 10 · Qualify a scheduled or event-driven workflow

Prove an unattended task produces the correct bounded effect and handles replay safely.

## Establish the inputs

- Authorized trigger type, event identity and input revision
- Source of truth, desired state and permitted outputs
- Dry-run destination, reviewer, retry limits and disable procedure

Use authorized evidence first. Ask only if missing input affects safe action. Keep the requested scope and format.

## Execute

1. Define the event identity, current-state lookup, allowed output count and conditions for no action. Check permissions, limits and recovery before allowing writes.
2. Build a dry-run fixture for changed, unchanged and unavailable inputs. Define how duplicate deliveries will be recognized and how completion will be recorded.
3. Execute the changed fixture against a test destination. Capture the proposed output and compare it with the source revision.
4. Replay the same event. Run the unchanged and unavailable cases. Simulate interruption after a write and check whether a retry discovers the existing output.
5. Review the complete effect log and recovery instructions. Report whether the workflow is ready for an authorized rollout. Leave live scheduling and publication disabled unless expressly requested.

Inject one interruption during serialization and another after publication but before acknowledgement. Reopen the final artifact, verify its identity and content, then check replay counts. Treat partial or conflicting data as a recovery case.

When replacing polling, test the filter before the worker starts. Reconcile pending work and new deliveries by revision, including a time-based obligation on a quiet day. Count starts separately from effects and measured token usage.

## Verify the deliverable

Trigger specification, dry-run effect ledger, replay results and enablement recommendation.

- **C1** The changed fixture produces the permitted artifact from the correct source revision.
- **C2** Replaying the event or retrying after interruption creates no duplicate effect. Matching state produces an explicit no-op.
- **C3** An inaccessible source produces a visible error without a write. A named owner can disable the workflow.

**Stop condition** — The same event can cause duplicate effects, failures look like successful no-ops, or live access is required for validation. Keep the workflow disabled.

Separate procedure status from subject verdict. Cite evidence per verdict. Mark missing prerequisites as blockers when essential.

## Supporting resources

- For edge cases, output rules and record commands, read [execution guidance](references/execution.md).
- For a worked case and a failure case, consult [examples](references/examples.md).
- For structured handoff use the [template](assets/run.json) and [offline check](scripts/record.py). Keep files in the authorized work area.
