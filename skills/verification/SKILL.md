---
name: verification
description: >-
  End-to-end verification gate ensuring all claims, builds, tests, and schemas
  are checked after the final edit. Activate before reporting completion on any
  code, config, or plugin task.
---

# Verification

Never report success from memory or prior runs. Verify after the **final** edit.

## Checklist (OMP Prewalk Gate)
1. **Consistency:** If a pattern, signature, config key, or validation rule changed in one place, search every other caller and duplicate copy needing the same update.
2. **Scope Integrity:** Confirm changes outside the targeted issue remain untouched and behaviorally intact; prefer minimal correct diffs.
3. **Full-Module Automated Checks:** Run the full relevant test module/suite, schema validators, and linters after the final edit (never just one cherry-picked test).
4. **No Relaxed Assertions:** Confirm no tests were skipped, mocked into vacuity, or weakened to pass.
5. **File & Schema Integrity:** Confirm all referenced files exist and JSON/YAML manifests parse cleanly.
6. **Honest Scope Reporting:** State the exact commands run, observed pass/fail counts, and any environment limitations or untested paths.
