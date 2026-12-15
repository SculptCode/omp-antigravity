# Workflow: Code Review

**Trigger:** Pre-merge audit, PR review, or post-implementation quality gate.

## Stages
1. **Diff Inspection:** Run `git status` and `git diff` to identify all changed files.
2. **Automated Checks:** Run project tests, typechecks, and linters.
3. **5-Point Audit:** Review Correctness, Security, Architecture/Quality, Test Integrity, and Docs/Contracts (via `omp-reviewer`).
4. **Report:** Emit verdict (`APPROVE` / `APPROVE_WITH_NOTES` / `CHANGES_REQUESTED`) with severity-ranked findings and exact `file:line` pointers.

## Verification Criteria
- Every finding references an observed line and concrete remediation.
