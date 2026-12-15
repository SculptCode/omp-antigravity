# Contributing to OMP for Antigravity

Thank you for contributing to **OMP for Antigravity**!

## Architecture Rules
1. **100% Native Antigravity:** Never invoke external OMP runtimes, proxy Antigravity auth/tokens, or add undocumented host hooks.
2. **Zero External Runtime Dependencies:** Keep `scripts/` implemented strictly with the Python standard library (`sqlite3` with FTS5, `json`, `pathlib`, etc.).
3. **Strict Manifest Compliance:**
   - `plugin.json` must contain only documented top-level Antigravity fields.
   - `agents/omp-*.md` must define `subagent: true`, `mainAgent: false`, explicit `tools`, and avoid built-in agent names.
   - `skills/<name>/SKILL.md` must match folder `name` and provide concise progressive-disclosure instructions.
   - `rules/AGENTS.md` must stay well under Antigravity's 24 KB per-file cap.
4. **No Secrets:** Never commit API keys, tokens, credentials, or personal machine paths.

## Local Development Workflow
1. Edit files in this repository.
2. Run the full test suite:
   ```bash
   python -m unittest discover -s tests -v
   ```
3. Sync your local Antigravity plugin install in-place:
   ```bash
   python scripts/install_plugin.py
   ```
4. If you edited `scripts/omp_memory_mcp.py` or `scripts/omp_memory_db.py`, restart `omp-antigravity_omp-memory` from **MCP Servers** settings in Antigravity.

## Building a Release Archive
```bash
python scripts/package_release.py
```
This produces `dist/omp-antigravity-v<version>.zip` and its `.sha256` checksum.
