---
name: subagent-delegation
description: >-
  Guidelines for writing effective subagent briefs, selecting workspace modes,
  and enforcing recursion/ownership boundaries when invoking Antigravity subagents.
---

# Subagent Delegation

Use this skill whenever invoking `omp-*` or built-in subagents via `invoke_subagent`.

## 1. Brief Contract
Every `invoke_subagent` prompt must specify:
- **Role & Objective:** What the subagent owns
- **Inputs & Paths:** Exact file paths, symbols, or prior findings (do not make the subagent re-discover what you already know)
- **Constraints:** Read-only vs. editable files, forbidden changes, safety rules
- **Done Criteria & Output Format:** Exact verification command or structured summary expected

## 2. Workspace Selection
- **Read-only (`omp-researcher`, `omp-planner`, `omp-reviewer`, `omp-architect`):** Use `Workspace: "inherit"`.
- **Disjoint writers:** Use `Workspace: "inherit"` with non-overlapping file lists.
- **Overlapping writers:** Use `Workspace: "share"` or `"branch"` and integrate carefully afterward.

## 3. Reuse & Lifecycle
- Continue an existing subagent's work with `send_message` using its `conversationId` instead of spawning a duplicate.
- Avoid deep recursion: subagents should generally execute their assigned track rather than spawning nested chains unless `omp-orchestrator` is explicitly coordinating.
