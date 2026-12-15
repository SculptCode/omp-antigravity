# Changelog

## 1.0.3 — 2026-12-15

### Improved (from deep OMP prompt & review-module inspection)
- **Cross-Boundary Dispatch Trace & Source-to-Sink Security (`agents/omp-reviewer.md`, `skills/code-review/SKILL.md`):** Added OMP `reviewer.md` / `security-reviewer.md` checks verifying consuming-side dispatch points outside diffs, provable-impact criteria, and `P0–P3` severity mapping.
- **Prewalk 3-Point Gate & Consistency (`skills/verification/SKILL.md`, `agents/omp-developer.md`):** Added caller/duplicate grep consistency check, scope-integrity check, and full-module verification gate from OMP `prewalk-checklist.md`.
- **Scout Thoroughness & Method Honesty (`agents/omp-researcher.md`):** Added `Quick`/`Medium`/`Thorough` depth calibration, alternate-search rule on empty results, and explicit method-unavailability honesty from OMP `scout.md`.
- **Eager-Task Threshold & Direct Entry (`rules/AGENTS.md`, `skills/task-decomposition/SKILL.md`):** Avoids spawning lone subagents for single-slice or ~30-line single-file tasks (`eager-task.md`) and prefers direct entry to named files/symbols (`system-prompt.md`).

## 1.0.2 — 2026-12-15

### Added & Improved
- **Zero-Ceremony Autonomous Behavior (`rules/AGENTS.md`):** Prompts require no manual OMP/agent/memory mentions; complexity routing, parallel delegation, verification, and durable memory/task-state persistence happen automatically.
- **Automatic `PreInvocation` Memory Recall (`scripts/omp_hooks.py`):** Queries `omp_memory.db` via FTS5 on `invocationNum == 0` using `lastUserInput` and `workspacePaths`, injecting relevant project memories and active task state automatically with version-aware per-conversation deduplication.

## 1.0.1 — 2026-12-15

### Fixed
- **Hook secret-guard false positive (`scripts/omp_hooks.py`):** Restricted file-write secret checks to `artifactDirectoryPath/scratch/` and memory storage paths so test files inside workspace `scratch/` folders are not blocked; added `call_mcp_tool` unwrapping.
- **In-place Windows update (`scripts/install_plugin.py`):** Syncs files in-place instead of `shutil.rmtree(target_dir)`, preventing `WinError 32` when a running MCP server holds a CWD handle on the plugin directory.
- **Hook concurrency & loop guard (`scripts/omp_hooks.py`):** Isolated hook state per conversation with atomic temp-file + `os.replace` writes, modulo 3x loop-guard prompting, and one-time `PreInvocation` active task-state reminder.
- **Memory search & redaction (`scripts/omp_memory_db.py`):** Fixed `contains_unredacted_secret` false positive on already-redacted `api_key=[REDACTED]` text, added Windows/Unix scope normalization, FTS5 prefix matching, wildcard recall, and `export_markdown`.
- **Isolated Python path safety:** Added explicit `sys.path` anchoring across all CLI/hook/MCP entrypoints (`PYTHONSAFEPATH=1` compatible).

### Added
- **Spill log compaction (`scripts/omp_context.py`):** Added `--spill-file` mode extracting head, diagnostic error/warning lines, and tail with secret redaction.
- **Expanded regression test suite (`tests/test_context.py` + expanded `test_hooks.py`, `test_memory_db.py`, `test_plugin_manifest.py`).**

## 1.0.0 — 2026-12-15

### Added
- Initial release of **OMP for Antigravity** (`plugin.json`, `mcp_config.json`, `hooks.json`, `rules/AGENTS.md`, 7 `omp-*` subagents, 12 selective skills, 6 workflows, SQLite+FTS5 memory MCP server, lifecycle hooks, context handoff CLI, reference docs, and initial test suite).
