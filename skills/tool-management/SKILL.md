---
name: tool-management
description: >-
  Safe tool selection, MCP integration, permission awareness, and error-recovery
  guidelines inspired by OMP tool-interceptor and MCPTool. Use when configuring
  MCP servers, debugging tool failures, or enforcing tool safety.
---

# Tool Management

Use Antigravity's native tools and configured MCP servers safely and predictably.

## 1. Tool Selection
- Prefer dedicated native tools (`read_file`, `edit_file`, `write_file`) over shell one-liners for file operations.
- Use `run_command` for search (`rg`), builds, tests, git, and scripts.
- Use `omp-memory` MCP tools for persistent memory operations rather than hand-editing SQLite files.

## 2. MCP & Credential Safety
- Never hardcode secrets in `mcp_config.json`; use environment/UI variables where supported.
- Prefix plugin MCP server names (`omp-memory`) to avoid global collisions.
- Respect Antigravity's permission policies (`always-proceed`, `request-review`, `strict`, `proceed-in-sandbox`) and `PreToolUse` hook decisions (`allow`, `deny`, `ask`, `force_ask`).

## 3. Error Recovery
- If a tool call fails, inspect the exact error message and arguments before retrying.
- If a `PreToolUse` hook blocks or warns about a repeated identical call (loop guard), change strategy immediately rather than retrying blindly.

See [Tool System Reference](../../references/tool-system.md) for MCP bridging and safety architecture details.
