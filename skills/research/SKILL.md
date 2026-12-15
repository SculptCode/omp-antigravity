---
name: research
description: >-
  Evidence-first codebase and technical research workflow. Use when exploring
  unfamiliar repositories, tracing architecture, or comparing design options
  before making changes.
---

# Research

Follow the [Research Workflow](../../workflows/research.md) or fan out `omp-researcher` subagents for multi-module surveys.

## Rules
1. **Locate Before Reading:** Use search (`rg -n`, `Select-String`, `Get-ChildItem`) to pinpoint files and lines first.
2. **Read Economically:** Use `StartLine`/`EndLine` on `read_file` to inspect targeted functions/classes.
3. **Verify Every Claim:** Only report file paths, symbol names, limits, and behaviors directly observed in files you read. Label any inference explicitly.
4. **Parallelize Wide Surveys:** For large repos, spawn parallel `omp-researcher` instances with disjoint module scopes.
