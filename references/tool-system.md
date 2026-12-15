# OMP Tool, MCP & Hook System Reference

Key mechanisms verified in `packages/coding-agent/src/tools/`, `mcp/`, `extensibility/extensions/`, and `security/`:

1. **Tool Wrapping & Preflight (`ExtensionToolWrapper`):** Enforces pre-resolved `deny` checks, `tool_call` interception/rewriting, approval gates (`always-ask`, `write`, `yolo`, `restrictedFolders`), and `tool_result` post-processing.
2. **MCP Bridging (`mcp/tool-bridge.ts`, `mcp/manager.ts`):** Bridges stdio/HTTP MCP servers with deterministic tool naming (`mcp__<server>_<tool>`), 64-char hash capping, and session-scoped tool grants.
3. **Security Scan Isolation (`security/coordinator.ts`, `security/preflight.ts`):** Validates scope paths, digests working trees, and runs restricted read-only sessions.
4. **Antigravity Mapping:** `mcp_config.json` (`${PLUGIN_ROOT}`, `${PLUGIN_DATA}`) + `hooks.json` (`SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`) provide native equivalents for tool bridging and pre/post execution gates.
