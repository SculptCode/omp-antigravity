"""Stdio JSON-RPC 2.0 MCP server exposing OMP persistent memory tools.

Zero external dependencies: uses Python stdlib + omp_memory_db.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from omp_memory_db import MemoryStore, VALID_CATEGORIES

SERVER_INFO = {
    "name": "omp-memory",
    "version": "1.0.3",
}

SUPPORTED_PROTOCOL_VERSIONS = frozenset({"2024-11-05", "2025-03-26", "2025-06-18"})
PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "omp_memory_store",
        "description": "Store or update a sanitized persistent memory (project, preference, decision, discovery, or lesson). Secrets are automatically redacted.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": sorted(VALID_CATEGORIES),
                    "description": "Memory category.",
                },
                "title": {"type": "string", "description": "Short unique title within category and scope."},
                "content": {"type": "string", "description": "Detailed memory content (no secrets)."},
                "project_scope": {"type": "string", "description": "Workspace/project identifier or 'global'.", "default": "global"},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Optional search tags."},
            },
            "required": ["category", "title", "content"],
        },
    },
    {
        "name": "omp_memory_recall",
        "description": "Full-text search (FTS5) over persistent memories filtered by optional project_scope and category.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search keywords."},
                "project_scope": {"type": "string", "description": "Optional project scope (also includes 'global')."},
                "category": {"type": "string", "enum": sorted(VALID_CATEGORIES)},
                "limit": {"type": "integer", "default": 8},
            },
            "required": ["query"],
        },
    },
    {
        "name": "omp_memory_list",
        "description": "List recent memories for a project scope or category.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_scope": {"type": "string"},
                "category": {"type": "string", "enum": sorted(VALID_CATEGORIES)},
                "limit": {"type": "integer", "default": 20},
            },
        },
    },
    {
        "name": "omp_memory_forget",
        "description": "Delete a memory entry by numeric ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "description": "Memory row ID."},
            },
            "required": ["id"],
        },
    },
    {
        "name": "omp_task_state_set",
        "description": "Persist active multi-step task state (objective, phase, completed/pending steps, blockers) for a project scope.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_scope": {"type": "string"},
                "objective": {"type": "string"},
                "phase": {"type": "string", "default": "in_progress"},
                "completed_steps": {"type": "array", "items": {"type": "string"}},
                "pending_steps": {"type": "array", "items": {"type": "string"}},
                "blockers": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["project_scope", "objective"],
        },
    },
    {
        "name": "omp_task_state_get",
        "description": "Retrieve persisted active task state for a project scope.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_scope": {"type": "string", "default": "global"},
            },
        },
    },
]


def handle_tool_call(store: MemoryStore, name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Execute an MCP tool call and return MCP content payload."""
    try:
        if name == "omp_memory_store":
            res = store.store_memory(
                category=args["category"],
                title=args["title"],
                content=args["content"],
                project_scope=args.get("project_scope", "global"),
                tags=args.get("tags"),
            )
        elif name == "omp_memory_recall":
            res = store.recall_memories(
                query=args["query"],
                project_scope=args.get("project_scope"),
                category=args.get("category"),
                limit=int(args.get("limit", 8)),
            )
        elif name == "omp_memory_list":
            res = store.list_memories(
                project_scope=args.get("project_scope"),
                category=args.get("category"),
                limit=int(args.get("limit", 20)),
            )
        elif name == "omp_memory_forget":
            deleted = store.forget_memory(int(args["id"]))
            res = {"deleted": deleted, "id": int(args["id"])}
        elif name == "omp_task_state_set":
            res = store.set_task_state(
                project_scope=args["project_scope"],
                objective=args["objective"],
                phase=args.get("phase", "in_progress"),
                completed_steps=args.get("completed_steps"),
                pending_steps=args.get("pending_steps"),
                blockers=args.get("blockers"),
            )
        elif name == "omp_task_state_get":
            res = store.get_task_state(project_scope=args.get("project_scope", "global"))
        else:
            return {
                "content": [{"type": "text", "text": json.dumps({"error": f"Unknown tool: {name}"})}],
                "isError": True,
            }
        return {"content": [{"type": "text", "text": json.dumps(res, indent=2)}]}
    except Exception as exc:
        return {
            "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
            "isError": True,
        }


def process_request(store: MemoryStore, req: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request and return response (or None for notifications)."""
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "notifications/initialized" or req_id is None:
        return None

    if method == "initialize":
        requested_ver = params.get("protocolVersion")
        negotiated_ver = requested_ver if requested_ver in SUPPORTED_PROTOCOL_VERSIONS else PROTOCOL_VERSION
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": negotiated_ver,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        result = handle_tool_call(store, tool_name, tool_args)
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OMP for Antigravity Stdio MCP Memory Server")
    parser.add_argument("--data-dir", help="Directory for SQLite memory database")
    args = parser.parse_args(argv)

    db_path: Path | None = None
    if args.data_dir and args.data_dir != "${PLUGIN_DATA}":
        db_path = Path(args.data_dir) / "omp_memory.db"

    store = MemoryStore(db_path=db_path)
    try:
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
            except json.JSONDecodeError as exc:
                err_resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": f"Parse error: {exc}"},
                }
                sys.stdout.write(json.dumps(err_resp) + "\n")
                sys.stdout.flush()
                continue

            resp = process_request(store, req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
    finally:
        store.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
