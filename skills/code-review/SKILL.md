---
name: code-review
description: >-
  Rigorous code review and security/correctness audit workflow inspired by OMP
  Advisor and SecurityCoordinator. Use when reviewing PRs, diffs, or completed
  implementations before delivery.
---

# Code Review

Follow the [Code Review Workflow](../../workflows/code-review.md) or delegate to `omp-reviewer`.

## Audit Checklist
1. **Diff Ground Truth:** Inspect actual `git diff` / `git status` and read modified files directly.
2. **Cross-Boundary Dispatch Check:** For every new or altered type, event, flag, or payload crossing a module boundary, verify the consuming-side dispatch point handles it (even outside the diff).
3. **Correctness:** Check edge cases, boundary conditions, error propagation, and concurrency/race hazards.
4. **Security (Source-to-Sink):** Trace untrusted inputs to sinks; check for hardcoded secrets, injection (SQL/command/path), missing validation, and unsafe defaults.
5. **Maintainability:** Flag duplicated logic, dead code, missing docstrings on new public APIs, and contract mismatches.
6. **Test Integrity:** Verify tests actually exercise the changed behavior without skipped or weakened assertions.

Report only provable, actionable findings ordered by severity (`CRITICAL/P0`, `HIGH/P1`, `MEDIUM/P2`, `LOW/P3`) with exact file paths and line numbers.
