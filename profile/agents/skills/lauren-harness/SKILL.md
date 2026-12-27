---
name: lauren-harness
description: Improve a coding-agent harness after recurring errors, or turn project guidance into testable constraints and verification tools.
---

# Improve the harness

Establish scope, the specific failure and evidence. Inspect relevant code, project guidance, tests, lint and CI. The read-only `python <skill-dir>/scripts/inventory.py <repo-root>` lists path signals, not proof that a check runs.

Prefer the smallest durable fix: make invalid states hard to express in code or API, then scoped static checks or regression tests, then concise guidance, then human review. Avoid broad refactors and global rules based on examples. Keep design and naming in review.

For a machine-checkable rule define its invariant, boundary, valid and invalid fixtures, exceptions and owner. Reuse the project toolchain. Test pass and fail cases, false positives and actual exit status. A CI job blocks merge only when required by branch policy; do not alter that policy or enable auto-merge.

For repeated deterministic work, do one unit manually before building a tool. Document inputs, outputs and effects; test isolated fixtures, repeat runs and error paths. Do not build a script just for a one-off task.

Use lauren-verify and lauren-evidence for user-path checks and evidence. Review the diff, edge cases and regressions safely. Record environment, command, result and gaps. Screenshots and green tests do not replace review. Use an independent reviewer only if available and justified by risk and budget.

If two fixes sharing an assumption fail, stop patching, record observations and test a competing hypothesis. Separately, when a class of error repeats, prevent it at the appropriate layer. Do not remove useful comments, error handling or tests as slop without behavioral evidence.

Report the layer chosen, evidence, checks run and residual risk. Preserve human review for infrastructure, databases, deployment and other high-risk work; do not merge, deploy, install or transmit data merely because a video suggests it.

Sources and scope: [references/sources.md](references/sources.md).
