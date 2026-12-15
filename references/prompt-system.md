# OMP Prompt & Skill System Reference

Key mechanisms verified in `packages/coding-agent/src/system-prompt.ts`, `capability/`, and `extensibility/skills.ts`:

1. **Cache-Friendly Multi-Block System Prompt (`buildSystemPrompt`):** Separates static policy/tool blocks from trailing `<project-context>` (`prompts/system/project-prompt.md`) so provider prompt-cache prefixes remain stable across working directories.
2. **Paragraph-Level Deduplication (`dedupeContainedContextFiles`, `dedupeAlwaysApplyRules`):** Prevents duplicate instructions when ancestor `AGENTS.md` / rules overlap.
3. **Capability Discovery (`capability/index.ts`, `discovery/index.ts`):** Priority-ordered providers load skills, rules, hooks, and MCP configs deterministically, resolving name collisions by shadowing or namespacing (`resolveCollision`).
4. **Antigravity Mapping:** Antigravity's `rules/AGENTS.md` (24 KB per-file cap, 20k-token rules budget) and progressive-disclosure `skills/<name>/SKILL.md` map directly to this pattern.
