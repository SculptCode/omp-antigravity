import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MCP_SCRIPT = ROOT / "scripts" / "omp_memory_mcp.py"


class TestMcpServer(unittest.TestCase):
    def test_stdio_jsonrpc_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            requests = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "ping"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "omp_memory_store",
                        "arguments": {
                            "category": "lesson",
                            "title": "Debounce PreInvocation",
                            "content": "Gate turn-level injections on invocationNum == 0.",
                            "project_scope": "omp-test",
                        },
                    },
                },
                {
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "tools/call",
                    "params": {
                        "name": "omp_memory_recall",
                        "arguments": {"query": "Debounce", "project_scope": "omp-test"},
                    },
                },
                {
                    "jsonrpc": "2.0",
                    "id": 6,
                    "method": "tools/call",
                    "params": {"name": "nonexistent_tool", "arguments": {}},
                },
            ]
            stdin_data = "\n".join(json.dumps(r) for r in requests) + "\n"
            proc = subprocess.run(
                [sys.executable, str(MCP_SCRIPT), "--data-dir", tmp],
                input=stdin_data,
                text=True,
                capture_output=True,
                timeout=10,
                check=True,
            )
            lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
            self.assertEqual([r["id"] for r in lines], [1, 2, 3, 4, 5, 6])

            tools = lines[2]["result"]["tools"]
            tool_names = {t["name"] for t in tools}
            self.assertIn("omp_memory_store", tool_names)
            self.assertIn("omp_task_state_set", tool_names)

            recall_payload = json.loads(lines[4]["result"]["content"][0]["text"])
            self.assertEqual(len(recall_payload), 1)
            self.assertEqual(recall_payload[0]["title"], "Debounce PreInvocation")

            self.assertTrue(lines[5]["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
