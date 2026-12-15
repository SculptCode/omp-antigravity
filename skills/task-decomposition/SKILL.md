---
name: task-decomposition
description: >-
  Coupling-aware task decomposition inspired by OMP AutoParallelCoordinator.
  Use when a user request has multiple parts, spans several modules, or needs
  a structured dependency graph before execution.
---

# Task Decomposition

Break complex requests into atomic subtasks while respecting data and file coupling.

## 1. Segment the Request
List each discrete deliverable or question from the user prompt.

## 2. Score Coupling (OMP Auto-Parallel Heuristic)
Two items are **coupled** if they:
- Edit the same file, function, schema, or shared interface
- Have a strict sequential dependency (B needs A's output to start)
- Involve a cross-cutting rename or coordinated migration

Two items are **independent** if they touch disjoint files/modules or are read-only investigations of separate subsystems.

## 3. Build Execution Tracks (OMP Eager-Task Threshold)
- **Work alone** when there is only ONE runnable slice, a direct answer, or a single-file edit under ~30 lines (a lone subagent adds handoff overhead without parallelism).
- **Merge coupled items** into a single sequential track.
- **Fan out in parallel** via `invoke_subagent` when 2+ independent tracks exist (keep batches focused at 2–5 subagents) and define explicit file ownership and done criteria for each track.
