# Workflow: Debugging

**Trigger:** Failing tests, runtime exceptions, build failures, or regressions.

## Stages
1. **Reproduce:** Execute the failing command/test and capture the exact error.
2. **Isolate:** Trace from symptom to root cause (`omp-debugger` for deep investigations).
3. **Loop-Guard Check:** If two attempts fail on the same hypothesis, halt and re-examine assumptions.
4. **Fix & Regression Test:** Apply the minimal root-cause fix and add a regression test.
5. **Record Lesson:** Save the non-obvious root cause as a `lesson` in `omp-memory`.

## Verification Criteria
- Reproducer passes after the final edit.
- Regression test added and full relevant suite passes.
