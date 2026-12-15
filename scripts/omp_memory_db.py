"""SQLite + FTS5 persistent memory engine for OMP for Antigravity.

Inspired by Oh My Pi's mnemopi (SQLite + FTS5) and memories/ (secret redaction
and prompt-injection neutralization) subsystems, implemented with Python stdlib only.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

VALID_CATEGORIES = frozenset({"project", "preference", "decision", "discovery", "lesson"})

_SECRET_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"),
        "[REDACTED_PRIVATE_KEY]",
    ),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"\bglpat-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_GITLAB_TOKEN]"),
    (re.compile(r"\b(?:npm|pypi)-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_PKG_TOKEN]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"), "[REDACTED_GOOGLE_KEY]"),
    (re.compile(r"\bya29\.[A-Za-z0-9_-]{20,}\b"), "[REDACTED_OAUTH_TOKEN]"),
    (re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b"), "[REDACTED_SLACK_TOKEN]"),
    (re.compile(r"(?i)\bBearer\s+(?!\[REDACTED)[A-Za-z0-9._~+/=-]{16,}"), "Bearer [REDACTED_TOKEN]"),
    (re.compile(r"([a-zA-Z][a-zA-Z0-9+.-]*://[^:\s/@]+:)(?!\[REDACTED\])([^@\s]{4,})(@)"), r"\1[REDACTED]\3"),
    (
        re.compile(
            r"(?i)\b(api[_-]?key|secret|password|passwd|access[_-]?token|auth[_-]?token)\s*[:=]\s*['\"]?(?!\[REDACTED\b)([^\s'\";]{8,})['\"]?"
        ),
        r"\1=[REDACTED]",
    ),
]

_INJECTION_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?i)</?(?:system|instructions|developer|prompt|tool_call)[^>]*>"), "[neutralized-tag]"),
    (re.compile(r"(?i)\bignore\s+(?:all\s+)?previous\s+instructions\b"), "[neutralized-directive]"),
]


def redact_secrets(text: str) -> str:
    """Strip common secret/token/credential patterns before persisting text."""
    result = text
    for pattern, replacement in _SECRET_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


def neutralize_injection(text: str) -> str:
    """Neutralize prompt-injection XML/directive markers in stored memory."""
    result = text
    for pattern, replacement in _INJECTION_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


def sanitize_text(text: str) -> str:
    """Apply secret redaction and prompt-injection neutralization."""
    return neutralize_injection(redact_secrets(text)).strip()


def contains_unredacted_secret(text: str) -> bool:
    """Return True if text matches any unredacted secret pattern."""
    return any(pattern.search(text) for pattern, _ in _SECRET_PATTERNS)


def normalize_scope(scope: str | None) -> str:
    """Normalize project scopes consistently across platforms (similar to OMP normalizeScopeCwd)."""
    if not scope:
        return "global"
    cleaned = sanitize_text(scope)
    if not cleaned:
        return "global"
    # Normalize filesystem paths while preserving plain project identifiers
    if "\\" in cleaned or "/" in cleaned or (len(cleaned) >= 2 and cleaned[1] == ":"):
        norm = cleaned.replace("\\", "/").rstrip("/")
        if len(norm) >= 2 and norm[1] == ":":
            norm = norm.lower()
        return norm or "global"
    return cleaned


def default_data_dir() -> Path:
    """Resolve the default persistent data directory for omp-memory."""
    env_dir = os.environ.get("PLUGIN_DATA")
    if env_dir:
        return Path(env_dir)
    return Path.home() / ".gemini" / "antigravity" / "omp-memory"


class MemoryStore:
    """SQLite + FTS5 memory store with automatic secret redaction."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        if db_path is None:
            data_dir = default_data_dir()
            data_dir.mkdir(parents=True, exist_ok=True)
            self.db_path = data_dir / "omp_memory.db"
        else:
            self.db_path = Path(db_path)
            if str(self.db_path) != ":memory:":
                self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path), timeout=5.0, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def __enter__(self) -> "MemoryStore":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def _init_schema(self) -> None:
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.execute("PRAGMA busy_timeout=5000")
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                project_scope TEXT NOT NULL DEFAULT 'global',
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '[]',
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                access_count INTEGER NOT NULL DEFAULT 0
            );

            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
                title,
                content,
                tags,
                category,
                project_scope,
                content='memories',
                content_rowid='id'
            );

            CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories BEGIN
                INSERT INTO memories_fts(rowid, title, content, tags, category, project_scope)
                VALUES (new.id, new.title, new.content, new.tags, new.category, new.project_scope);
            END;

            CREATE TRIGGER IF NOT EXISTS memories_ad AFTER DELETE ON memories BEGIN
                INSERT INTO memories_fts(memories_fts, rowid, title, content, tags, category, project_scope)
                VALUES ('delete', old.id, old.title, old.content, old.tags, old.category, old.project_scope);
            END;

            CREATE TRIGGER IF NOT EXISTS memories_au AFTER UPDATE ON memories BEGIN
                INSERT INTO memories_fts(memories_fts, rowid, title, content, tags, category, project_scope)
                VALUES ('delete', old.id, old.title, old.content, old.tags, old.category, old.project_scope);
                INSERT INTO memories_fts(rowid, title, content, tags, category, project_scope)
                VALUES (new.id, new.title, new.content, new.tags, new.category, new.project_scope);
            END;

            CREATE TABLE IF NOT EXISTS task_states (
                project_scope TEXT PRIMARY KEY,
                objective TEXT NOT NULL,
                phase TEXT NOT NULL DEFAULT 'init',
                completed_steps TEXT NOT NULL DEFAULT '[]',
                pending_steps TEXT NOT NULL DEFAULT '[]',
                blockers TEXT NOT NULL DEFAULT '[]',
                updated_at REAL NOT NULL
            );
            """
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def store_memory(
        self,
        category: str,
        title: str,
        content: str,
        project_scope: str = "global",
        tags: list[str] | None = None,
    ) -> dict[str, Any]:
        """Store or update a sanitized memory entry."""
        if category not in VALID_CATEGORIES:
            raise ValueError(f"Invalid category '{category}'. Must be one of: {sorted(VALID_CATEGORIES)}")

        clean_scope = normalize_scope(project_scope)
        clean_title = sanitize_text(title)
        clean_content = sanitize_text(content)
        clean_tags = [sanitize_text(t) for t in (tags or []) if sanitize_text(t)]
        if not clean_title or not clean_content:
            raise ValueError("Both title and content must be non-empty after sanitization.")

        now = time.time()
        tags_json = json.dumps(clean_tags)

        existing = self._conn.execute(
            "SELECT id FROM memories WHERE category = ? AND project_scope = ? AND title = ?",
            (category, clean_scope, clean_title),
        ).fetchone()

        if existing:
            mem_id = int(existing["id"])
            self._conn.execute(
                """
                UPDATE memories
                SET content = ?, tags = ?, updated_at = ?
                WHERE id = ?
                """,
                (clean_content, tags_json, now, mem_id),
            )
            action = "updated"
        else:
            cur = self._conn.execute(
                """
                INSERT INTO memories (category, project_scope, title, content, tags, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (category, clean_scope, clean_title, clean_content, tags_json, now, now),
            )
            mem_id = int(cur.lastrowid)
            action = "created"

        self._conn.commit()
        return {
            "id": mem_id,
            "action": action,
            "category": category,
            "project_scope": clean_scope,
            "title": clean_title,
        }

    def recall_memories(
        self,
        query: str,
        project_scope: str | None = None,
        category: str | None = None,
        limit: int = 8,
    ) -> list[dict[str, Any]]:
        """Search memories using FTS5 prefix matching with LIKE and wildcard fallback."""
        limit = max(1, min(limit, 50))
        norm_scope = normalize_scope(project_scope) if project_scope else None
        stripped = query.strip()

        if stripped in {"", "*"}:
            sql = "SELECT * FROM memories WHERE 1=1"
            params: list[Any] = []
            if norm_scope:
                sql += " AND (project_scope = ? OR project_scope = 'global')"
                params.append(norm_scope)
            if category:
                sql += " AND category = ?"
                params.append(category)
            if norm_scope:
                sql += " ORDER BY (project_scope = ?) DESC, updated_at DESC LIMIT ?"
                params.append(norm_scope)
            else:
                sql += " ORDER BY updated_at DESC LIMIT ?"
            params.append(limit)
            rows = self._conn.execute(sql, params).fetchall()
        else:
            tokens = re.findall(r"[A-Za-z0-9_]+", stripped)
            rows = []
            if tokens:
                fts_query = " OR ".join(f"{t}*" for t in tokens[:12])
                sql = """
                    SELECT m.*
                    FROM memories_fts f
                    JOIN memories m ON m.id = f.rowid
                    WHERE memories_fts MATCH ?
                """
                params = [fts_query]
                if norm_scope:
                    sql += " AND (m.project_scope = ? OR m.project_scope = 'global')"
                    params.append(norm_scope)
                if category:
                    sql += " AND m.category = ?"
                    params.append(category)
                if norm_scope:
                    sql += " ORDER BY (m.project_scope = ?) DESC, bm25(memories_fts), m.updated_at DESC LIMIT ?"
                    params.append(norm_scope)
                else:
                    sql += " ORDER BY bm25(memories_fts), m.updated_at DESC LIMIT ?"
                params.append(limit)
                rows = self._conn.execute(sql, params).fetchall()

            if not rows:
                like = f"%{stripped}%"
                sql = "SELECT * FROM memories WHERE (title LIKE ? OR content LIKE ?)"
                params = [like, like]
                if norm_scope:
                    sql += " AND (project_scope = ? OR project_scope = 'global')"
                    params.append(norm_scope)
                if category:
                    sql += " AND category = ?"
                    params.append(category)
                if norm_scope:
                    sql += " ORDER BY (project_scope = ?) DESC, updated_at DESC LIMIT ?"
                    params.append(norm_scope)
                else:
                    sql += " ORDER BY updated_at DESC LIMIT ?"
                params.append(limit)
                rows = self._conn.execute(sql, params).fetchall()

        ids = [int(r["id"]) for r in rows]
        if ids:
            placeholders = ",".join("?" for _ in ids)
            self._conn.execute(
                f"UPDATE memories SET access_count = access_count + 1 WHERE id IN ({placeholders})",
                ids,
            )
            self._conn.commit()

        results = [self._row_to_dict(r) for r in rows]
        for item in results:
            item["access_count"] += 1
        return results

    def list_memories(
        self,
        project_scope: str | None = None,
        category: str | None = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """List recent memories filtered by normalized scope and/or category."""
        limit = max(1, min(limit, 100))
        norm_scope = normalize_scope(project_scope) if project_scope else None
        sql = "SELECT * FROM memories WHERE 1=1"
        params: list[Any] = []
        if norm_scope:
            sql += " AND project_scope = ?"
            params.append(norm_scope)
        if category:
            sql += " AND category = ?"
            params.append(category)
        sql += " ORDER BY updated_at DESC LIMIT ?"
        params.append(limit)
        rows = self._conn.execute(sql, params).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def forget_memory(self, memory_id: int) -> bool:
        """Delete a memory entry by ID. Returns True if a row was deleted."""
        cur = self._conn.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
        self._conn.commit()
        return cur.rowcount > 0

    def set_task_state(
        self,
        project_scope: str,
        objective: str,
        phase: str = "in_progress",
        completed_steps: list[str] | None = None,
        pending_steps: list[str] | None = None,
        blockers: list[str] | None = None,
    ) -> dict[str, Any]:
        """Persist active task state for a project scope."""
        clean_scope = normalize_scope(project_scope)
        clean_obj = sanitize_text(objective)
        clean_phase = sanitize_text(phase) or "in_progress"
        clean_done = [sanitize_text(s) for s in (completed_steps or []) if sanitize_text(s)]
        clean_pending = [sanitize_text(s) for s in (pending_steps or []) if sanitize_text(s)]
        clean_blockers = [sanitize_text(s) for s in (blockers or []) if sanitize_text(s)]
        now = time.time()

        self._conn.execute(
            """
            INSERT INTO task_states (project_scope, objective, phase, completed_steps, pending_steps, blockers, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(project_scope) DO UPDATE SET
                objective = excluded.objective,
                phase = excluded.phase,
                completed_steps = excluded.completed_steps,
                pending_steps = excluded.pending_steps,
                blockers = excluded.blockers,
                updated_at = excluded.updated_at
            """,
            (
                clean_scope,
                clean_obj,
                clean_phase,
                json.dumps(clean_done),
                json.dumps(clean_pending),
                json.dumps(clean_blockers),
                now,
            ),
        )
        self._conn.commit()
        return self.get_task_state(clean_scope) or {}

    def get_task_state(self, project_scope: str = "global") -> dict[str, Any] | None:
        """Retrieve persisted active task state for a project scope."""
        norm_scope = normalize_scope(project_scope)
        row = self._conn.execute(
            "SELECT * FROM task_states WHERE project_scope = ?",
            (norm_scope,),
        ).fetchone()
        if not row:
            return None
        return {
            "project_scope": row["project_scope"],
            "objective": row["objective"],
            "phase": row["phase"],
            "completed_steps": json.loads(row["completed_steps"]),
            "pending_steps": json.loads(row["pending_steps"]),
            "blockers": json.loads(row["blockers"]),
            "updated_at": row["updated_at"],
        }

    def export_markdown(self, project_scope: str | None = None, limit: int = 50) -> str:
        """Render a concise MEMORY.md snapshot for inspection or handoff."""
        items = self.list_memories(project_scope=project_scope, limit=limit)
        header = f"# OMP Memory Snapshot ({normalize_scope(project_scope) if project_scope else 'all'})"
        if not items:
            return f"{header}\n\n_No stored memories._\n"
        lines = [header, ""]
        for item in items:
            tags = f" `[{', '.join(item['tags'])}]`" if item["tags"] else ""
            lines.append(f"## [{item['category']}] {item['title']}{tags}")
            lines.append(f"- Scope: `{item['project_scope']}` | ID: `{item['id']}` | Recalls: `{item['access_count']}`")
            lines.append("")
            lines.append(item["content"])
            lines.append("")
        return "\n".join(lines)

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": int(row["id"]),
            "category": row["category"],
            "project_scope": row["project_scope"],
            "title": row["title"],
            "content": row["content"],
            "tags": json.loads(row["tags"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "access_count": int(row["access_count"]),
        }
