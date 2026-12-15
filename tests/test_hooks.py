import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
HOOKS_SCRIPT = SCRIPTS_DIR / "omp_hooks.py"

sys.path.insert(0, str(SCRIPTS_DIR))
from omp_memory_db import MemoryStore


def run_hook(event: str, payload: dict, extra_env: dict[str, str] | None = None, cwd: str | None = None) -> dict:
    env = os.environ.copy()
    env["PYTHONSAFEPATH"] = "1"
    if extra_env:
        env.update(extra_env)
    proc = subprocess.run(
        [sys.executable, str(HOOKS_SCRIPT), event],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        timeout=10,
        env=env,
        cwd=cwd,
        check=True,
    )
    return json.loads(proc.stdout.strip())


class TestHooks(unittest.TestCase):
    def test_session_start_works_from_foreign_cwd_with_safepath(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = run_hook("SessionStart", {"conversationId": "c1", "workspacePaths": ["/repo"]}, cwd=tmp)
            self.assertIn("injectSteps", out)
            msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("OMP for Antigravity", msg)

    def test_pre_tool_use_secret_guard_no_false_positive_on_workspace_scratch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            artifact_dir = Path(tmp) / "brain" / "conv-1"
            artifact_dir.mkdir(parents=True)

            ws_test_out = run_hook(
                "PreToolUse",
                {
                    "conversationId": "c2",
                    "artifactDirectoryPath": str(artifact_dir),
                    "toolCall": {
                        "id": "t0",
                        "name": "write_file",
                        "args": {
                            "Path": r"C:\Users\dev\.gemini\antigravity\scratch\my-app\tests\test_auth.py",
                            "Content": "TOKEN = 'sk-1234567890abcdefghij'",
                        },
                    },
                },
            )
            self.assertEqual(ws_test_out["decision"], "allow")

            mcp_deny = run_hook(
                "PreToolUse",
                {
                    "conversationId": "c2",
                    "artifactDirectoryPath": str(artifact_dir),
                    "toolCall": {
                        "id": "t1",
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": "omp-antigravity_omp-memory",
                            "ToolName": "omp_memory_store",
                            "Arguments": {"content": "my key is sk-1234567890abcdefghij"},
                        },
                    },
                },
            )
            self.assertEqual(mcp_deny["decision"], "deny")

            scratch_deny = run_hook(
                "PreToolUse",
                {
                    "conversationId": "c2",
                    "artifactDirectoryPath": str(artifact_dir),
                    "toolCall": {
                        "id": "t2",
                        "name": "write_file",
                        "args": {
                            "Path": str(artifact_dir / "scratch" / "handoff.md"),
                            "Content": "Bearer abcdefghijklmnopqrstuvwxyz",
                        },
                    },
                },
            )
            self.assertEqual(scratch_deny["decision"], "deny")

            ask_out = run_hook(
                "PreToolUse",
                {
                    "conversationId": "c2",
                    "artifactDirectoryPath": str(artifact_dir),
                    "toolCall": {
                        "id": "t3",
                        "name": "run_command",
                        "args": {"CommandLine": "git push --force origin main"},
                    },
                },
            )
            self.assertEqual(ask_out["decision"], "ask")

    def test_loop_guard_and_auto_recall_in_pre_invocation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            plugin_data = Path(tmp) / "plugin_data"
            with MemoryStore(plugin_data / "omp_memory.db") as store:
                store.set_task_state(
                    project_scope=r"C:\Projects\Demo",
                    objective="Finish migration",
                    phase="implementing",
                    pending_steps=["Add tests"],
                )
                store.store_memory(
                    category="decision",
                    title="Auth JWT strategy",
                    content="Use RS256 signed tokens with 15m TTL for API auth.",
                    project_scope=r"C:\Projects\Demo",
                )

            call_payload = {
                "conversationId": "c3",
                "artifactDirectoryPath": tmp,
                "toolCall": {"id": "t4", "name": "run_command", "args": {"CommandLine": "pytest"}},
            }
            self.assertEqual(run_hook("PreToolUse", call_payload)["decision"], "allow")
            self.assertEqual(run_hook("PreToolUse", call_payload)["decision"], "allow")
            third = run_hook("PreToolUse", call_payload)
            self.assertEqual(third["decision"], "ask")
            self.assertEqual(run_hook("PreToolUse", call_payload)["decision"], "allow")
            self.assertEqual(run_hook("PreToolUse", call_payload)["decision"], "allow")
            self.assertEqual(run_hook("PreToolUse", call_payload)["decision"], "ask")

            for _ in range(3):
                run_hook(
                    "PostToolUse",
                    {"conversationId": "c3", "artifactDirectoryPath": tmp, "error": "exit status 1"},
                )

            # Mid-turn invocationNum != 0 must inject nothing
            mid_turn = run_hook(
                "PreInvocation",
                {"conversationId": "c3", "artifactDirectoryPath": tmp, "invocationNum": 2},
                extra_env={"PLUGIN_DATA": str(plugin_data)},
            )
            self.assertEqual(mid_turn, {})

            # First turn-start injects Loop Guard + Task State + Auto-Recalled Memory matching lastUserInput
            turn_start = run_hook(
                "PreInvocation",
                {
                    "conversationId": "c3",
                    "artifactDirectoryPath": tmp,
                    "invocationNum": 0,
                    "workspacePaths": [r"c:\projects\demo"],
                    "lastUserInput": "Fix the API auth token expiration bug",
                },
                extra_env={"PLUGIN_DATA": str(plugin_data)},
            )
            self.assertEqual(len(turn_start["injectSteps"]), 3)
            combined = " ".join(s["systemMessage"]["systemMessage"] for s in turn_start["injectSteps"])
            self.assertIn("OMP Loop Guard", combined)
            self.assertIn("Finish migration", combined)
            self.assertIn("Auth JWT strategy", combined)

            # Next turn with unchanged memories must NOT re-inject the same entries
            turn_start_2 = run_hook(
                "PreInvocation",
                {
                    "conversationId": "c3",
                    "artifactDirectoryPath": tmp,
                    "invocationNum": 0,
                    "workspacePaths": [r"c:\projects\demo"],
                    "lastUserInput": "Fix the API auth token expiration bug",
                },
                extra_env={"PLUGIN_DATA": str(plugin_data)},
            )
            self.assertEqual(turn_start_2, {})

            # Updating the memory causes only the updated memory to re-inject on the next turn
            with MemoryStore(plugin_data / "omp_memory.db") as store:
                store.store_memory(
                    category="decision",
                    title="Auth JWT strategy",
                    content="Updated: Use RS256 signed tokens with 30m TTL for API auth.",
                    project_scope=r"C:\Projects\Demo",
                )
            turn_start_3 = run_hook(
                "PreInvocation",
                {
                    "conversationId": "c3",
                    "artifactDirectoryPath": tmp,
                    "invocationNum": 0,
                    "workspacePaths": [r"c:\projects\demo"],
                    "lastUserInput": "Check auth TTL",
                },
                extra_env={"PLUGIN_DATA": str(plugin_data)},
            )
            self.assertEqual(len(turn_start_3["injectSteps"]), 1)
            self.assertIn("30m TTL", turn_start_3["injectSteps"][0]["systemMessage"]["systemMessage"])


if __name__ == "__main__":
    unittest.main()
