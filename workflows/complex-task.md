# Workflow: Complex Task Execution

**Trigger:** Multi-step, cross-module, or ambiguous high-impact requests.

## Stages
1. **Recall & Context Load:** Query `omp_memory_recall` for project decisions and lessons. Record initial task state via `omp_task_state_set`.
2. **Parallel Discovery:** Launch `omp-researcher` (and `omp-architect` if design choices exist) in parallel for disjoint subsystems.
3. **Planning:** Invoke `omp-planner` to produce a dependency-ordered plan. Surface steps via `update_steps`.
4. **Parallel Implementation:** Partition independent deliverables and invoke `omp-developer` subagents concurrently. Keep coupled edits on a single track.
5. **Context Handoff:** Between stages, run `scripts/omp_context.py` or summarize key file paths/decisions into `scratch/` to avoid context bloat.
6. **Review & Verification:** Invoke `omp-reviewer` on the final diff and run the full test/lint suite. Store durable lessons in `omp-memory`.

## Verification Criteria
- All `update_steps` items marked `done`.
- Zero unverified claims; all tests/linters pass after the last edit.
