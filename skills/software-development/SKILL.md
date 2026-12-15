---
name: software-development
description: >-
  Structured software engineering workflow combining planning, modular
  implementation, and verification. Use for feature implementation, refactoring,
  and multi-file code changes.
---

# Software Development

Follow the [Development Workflow](../../workflows/development.md) for disciplined implementation.

## Workflow
1. **Locate & Understand:** Inspect existing code, tests, and conventions (`omp-researcher` for unfamiliar codebases).
2. **Design & Plan:** For non-trivial changes, draft a plan (`omp-planner` or `omp-architect`) and surface steps with `update_steps`.
3. **Implement Modularly:**
   - Reuse existing helpers and patterns; avoid duplicating logic.
   - Keep functions small, single-purpose, and shallowly nested.
   - Preserve unrelated comments and docstrings.
4. **Verify:** Run the relevant test suite, typechecker, and linter after the final edit. For significant changes, invoke `omp-reviewer` before finalizing.
