# OMP Agent Runtime & Orchestration Reference

Key mechanisms verified in `packages/agent/src/` and `packages/coding-agent/src/task/`:

1. **Two-Level Execution Loop (`agent-loop.ts` `runLoopBody`):** Inner loop processes tool calls and steering; outer loop drains follow-ups and emits `agent_end`. Guarantees `tool_use`/`tool_result` pairing via `createSyntheticToolResultMessage` on errors/aborts.
2. **Batch & Bounded Parallel Delegation (`task/index.ts`, `task/parallel.ts`):** `TaskTool` coordinates concurrent `SpawnRun`s behind a session `Semaphore` (`task.maxConcurrency = 32`), supporting `blocking: true` inline fan-out (`mapWithConcurrencyLimitAllSettled`) and async `AsyncJobManager` background jobs.
3. **Coupling-Aware Auto-Parallel (`auto-parallel/planner.ts`):** `segmentRequest` splits multi-part prompts (`2..16` items) and groups coupled tasks via union-find (`COUPLED_AT = 0.35`) so independent tracks run in parallel.
4. **Loop Guards (`advisor/loop-guard.ts`):** `AdvisorLoopGuard` detects repeated identical tool calls, issues one redirect notice, and aborts if the loop persists. Adapted in `scripts/omp_hooks.py` (`_LOOP_GUARD_THRESHOLD = 3`).
