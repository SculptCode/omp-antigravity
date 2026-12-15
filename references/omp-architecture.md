# OMP High-Level Architecture Reference

Verified against `can1357/oh-my-pi` (`packages/`):

- **`packages/agent`:** Core stateless/stateful LLM + tool execution loop (`agent.ts`, `agent-loop.ts`), live mid-stream steering (`live-steering.ts`), speculative tool launch coordination (`speculative-execution.ts`), output token clamping (`output-budget.ts`), and multi-strategy compaction (`compaction/`).
- **`packages/coding-agent`:** Full developer agent harness including system prompt builder (`system-prompt.ts`), subagent `TaskTool` & `WorkPool` (`task/`), auto-parallel coupling planner (`auto-parallel/`), plan mode (`plan-mode/`), goal runtime (`goals/`), capability/discovery registry (`capability/`, `discovery/`), extension/hook/skill loaders (`extensibility/`), MCP host/bridge (`mcp/`), security scan coordinator (`security/`), advisor loop guards (`advisor/`), and session JSONL tree manager (`session/`).
- **`packages/mnemopi`:** SQLite + FTS5 + episodic/working memory graph (`db.ts`, `core/beam/`).
- **`packages/snapcompact`:** Zero-LLM bitmap rasterization archive for discarded conversation turns (`snapcompact.ts`).

**OMP for Antigravity** extracts the portable orchestration, memory, safety, and context-hygiene architectures from these packages while running 100% natively on Antigravity's runtime.
