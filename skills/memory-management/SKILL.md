---
name: memory-management
description: >-
  Persistent structured memory workflow using the omp-memory MCP server
  (SQLite + FTS5). Use to recall project context at startup and store durable
  decisions, user preferences, lessons learned, and active task state.
---

# Memory Management

OMP for Antigravity separates **persistent project/user memory** (stored in `omp-memory` SQLite+FTS5) from **ephemeral turn context**.

## 1. Memory Categories
- `project`: Repository architecture, build/test commands, module layout
- `decision`: Architectural choices, schema contracts, trade-offs (ADRs)
- `preference`: User style, language, workflow, or tooling preferences
- `discovery`: Non-obvious codebase quirks, invariants, or root causes
- `lesson`: Mistakes avoided and verified fixes (inspired by OMP `learned.md`)

## 2. MCP Tools (`omp-antigravity_omp-memory`)
When invoking via `call_mcp_tool`, use `ServerName: "omp-antigravity_omp-memory"`:
- **Start of non-trivial task:** Call `omp_memory_recall` with keywords from the user request and `project_scope` (workspace path or name).
- **Store durable knowledge:** Call `omp_memory_store` with `category`, `title`, `content`, `project_scope`, and optional `tags`.
- **Track active task state:** Use `omp_task_state_set` / `omp_task_state_get` to persist current phase, pending items, and blockers across turns.
- **Inspect or prune:** Use `omp_memory_list` and `omp_memory_forget` to keep memory clean and accurate.

## 3. Security Rule (Strict)
**Never** store API keys, tokens, passwords, private keys, or credentials in memory. The `omp-memory` server automatically redacts common secret patterns and neutralizes prompt-injection markers, but you must also avoid passing secrets in the first place.
