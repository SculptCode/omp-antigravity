---
name: omp-core
description: >-
  Core OMP for Antigravity orchestration protocol. Activate on complex,
  multi-step, or cross-domain tasks to classify complexity, select specialized
  skills/subagents, maintain context hygiene, and enforce end-to-end verification.
---

# OMP Core Protocol

Use this skill as the master coordination loop for non-trivial requests.

## 1. Classify & Route
- **Simple (1-2 steps):** Execute directly; do not spawn subagents.
- **Moderate (single track):** Activate the relevant domain skill (`software-development`, `debugging`, `research`, `code-review`) and verify.
- **Complex / Multi-track:** Follow the [Complex Task Workflow](../../workflows/complex-task.md):
  1. Recall relevant project memory (`omp_memory_recall` if `omp-memory` MCP is available).
  2. Decompose into coupled vs. independent subtasks (`task-decomposition`).
  3. Update live progress (`update_steps` + `update_focus`).
  4. Delegate independent tracks in parallel (`subagent-delegation`).
  5. Maintain context hygiene between stages (`context-management`).
  6. Verify & review (`verification` + `omp-reviewer`), then store durable lessons (`omp_memory_store`).

## 2. Selective Skill Activation
Load only the skills needed for the active phase. Never bulk-read all `SKILL.md` files into context.

## 3. Verification Gate
Before reporting completion, verify that all edited files exist, tests/linters pass after the final edit, and no secrets were written to memory or artifacts.

For full architectural mappings and platform boundaries, see [Compatibility Matrix](../../references/compatibility-matrix.md).
