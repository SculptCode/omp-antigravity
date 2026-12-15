---
name: context-management
description: >-
  Context hygiene, offloading, protection, and handoff compaction inspired by
  OMP pruning, shake, tool-protection, and handoff. Use on long sessions or
  multi-stage workflows to prevent context bloat and preserve critical state.
---

# Context Management

Keep the active context window focused, accurate, and free of stale noise.

## 1. Protected Context (Never Drop)
Inspired by OMP `tool-protection.ts` and `plan-protection.ts`:
- Active `SKILL.md` instructions currently governing the task
- The approved implementation plan and user constraints
- Active task state and recent error traces

## 2. Offload Bulky Outputs
- Do not paste multi-hundred-line logs, full file dumps, or raw search outputs into chat or subagent briefs.
- Save large intermediate outputs to `artifactDirectoryPath/scratch/` and pass file paths + line ranges instead.
- Read files economically (`StartLine`/`EndLine` under ~150 lines after `rg`/`Select-String` lookup).

## 3. Stage-Boundary Handoff & Spill Compaction
When finishing a major stage (e.g., Research -> Implementation) or dealing with oversized logs, use [omp_context.py](../../scripts/omp_context.py) (installed at `~/.gemini/config/plugins/omp-antigravity/scripts/omp_context.py`):
- **Stage handoff:** `python ...omp_context.py --objective "..." --stage "..." --decision "..." --file "..." --out <scratch>/handoff.md`
- **Log spill compaction:** `python ...omp_context.py --spill-file <raw.log> --out <scratch>/summary.md`

See [OMP Context System](../../references/context-system.md) for background on OMP's pruning and protection rules.
