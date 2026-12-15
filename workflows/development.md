# Workflow: Software Development

**Trigger:** Feature implementation, refactoring, or multi-file engineering changes.

## Stages
1. **Inspect:** Locate target files, existing helpers, and test patterns.
2. **Plan:** For 3+ file changes, use `omp-planner` and `update_steps`.
3. **Implement:** Edit modularly (`omp-developer` for parallel tracks). Keep functions focused and avoid duplicating logic.
4. **Test & Lint:** Run unit/integration tests and linters after the final edit.
5. **Review:** For substantial changes, run `omp-reviewer` to catch edge cases or security issues.

## Verification Criteria
- All new/modified behavior is covered by passing tests.
- No regressions in existing tests.
