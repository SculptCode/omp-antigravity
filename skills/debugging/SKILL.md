---
name: debugging
description: >-
  Systematic root-cause debugging workflow with loop-guard discipline. Use when
  investigating failing tests, runtime exceptions, build errors, or regressions.
---

# Debugging

Follow the [Debugging Workflow](../../workflows/debugging.md) or delegate to `omp-debugger`.

## Protocol
1. **Reproduce:** Run the exact failing command/test and capture the error output.
2. **Hypothesize & Isolate:** Trace the stack/data flow from symptom to root cause. Read only the relevant code sections.
3. **Loop Guard (OMP Advisor Pattern):** Never repeat the same failing command or speculative edit more than twice. If a hypothesis fails twice, step back and inspect surrounding assumptions or add targeted diagnostics.
4. **Minimal Fix & Regression Test:** Fix the root cause, add a regression test, and re-run the full relevant suite.
5. **Record Lesson:** If the bug revealed a non-obvious trap, store a concise `lesson` in `omp-memory`.
