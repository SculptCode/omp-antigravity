# Workflow: Research & Analysis

**Trigger:** Unfamiliar codebase exploration, architecture mapping, or dependency investigation.

## Stages
1. **Scope Partitioning:** Split the target into disjoint modules/questions.
2. **Parallel Read-Only Survey:** Launch `omp-researcher` subagents in parallel, each with an explicit module list and output schema.
3. **Synthesis & Gap Check:** Merge findings, verify cited file paths and symbol names, and mark any uninspected areas explicitly.
4. **Memory Persistence:** Store durable architectural discoveries in `omp-memory` (`category: "project"` or `"discovery"`).

## Verification Criteria
- Every cited path and symbol was directly observed in files read during the session.
- Zero unintended file mutations.
