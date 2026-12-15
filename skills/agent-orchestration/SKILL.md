---
name: agent-orchestration
description: >-
  Multi-agent coordination patterns inspired by OMP TaskTool and AutoParallel.
  Use when coordinating multiple specialized agents (researcher, planner,
  architect, developer, reviewer, debugger) across dependent or parallel stages.
---

# Agent Orchestration

Coordinate specialized Antigravity subagents using native `invoke_subagent`, `send_message`, and `manage_subagents` tools.

## Stage Pipeline
1. **Explore & Design:** Run `omp-researcher` (and `omp-architect` for design decisions) in parallel when investigating multiple subsystems.
2. **Plan:** Invoke `omp-planner` in read-only mode to produce a dependency-ordered plan before mutating code.
3. **Implement:** Fan out independent file/module tracks to `omp-developer` instances in a single turn. Use `Workspace: "share"` or `"branch"` if concurrent writers touch overlapping areas, or partition file ownership strictly.
4. **Verify & Review:** Run `omp-reviewer` and concrete test suites. If failures arise, route to `omp-debugger`.

## Reactive Waiting Rule
Never poll subagents in a loop. Launch parallel `invoke_subagent` calls, then either do non-overlapping work or end the turn to receive reactive completion messages.

See [Multi-Agent Collaboration Workflow](../../workflows/multi-agent-collaboration.md).
