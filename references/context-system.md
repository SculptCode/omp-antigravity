# OMP Context & Memory System Reference

Key mechanisms verified in `packages/agent/src/compaction/`, `packages/coding-agent/src/memories/`, and `packages/mnemopi/src/`:

1. **Tool Output Pruning (`pruning.ts`):** Elides superseded file reads (`SUPERSEDED_NOTICE`) and uneventful results (`USELESS_NOTICE`) while respecting `cacheLookbackFloor` and `cacheWarmSuffixTokens` (`8_000`) to avoid busting warm prompt caches.
2. **Protected Tool Results (`tool-protection.ts`):** Exempts `skill://` reads (`isSkillReadToolResult`) and spill recovery reads (`isArtifactRecoveryToolResult`) from pruning/shaking.
3. **Structured Handoffs (`compaction.ts` `generateHandoff`):** Preserves objective, decisions, active files, and remaining steps across compaction boundaries. Adapted in `scripts/omp_context.py`.
4. **Memory Safety (`memories/index.ts`):** Runs `redactSecrets` + `neutralizeInjection` before persisting to `learned.md` or SQLite. Adapted in `scripts/omp_memory_db.py` (`sanitize_text`).
