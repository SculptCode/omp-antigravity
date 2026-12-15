import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from omp_context import build_handoff_markdown, compact_spill_text


class TestContextHelper(unittest.TestCase):
    def test_handoff_redacts_secrets(self) -> None:
        md = build_handoff_markdown(
            objective="Deploy service without sk-1234567890abcdefghij",
            stage="Implementation",
            decisions=["Use WAL mode"],
            files=["scripts/omp_memory_db.py"],
            completed=["Schema designed"],
            remaining=["Run tests"],
            verification="unittest passes",
        )
        self.assertIn("OMP Stage Handoff", md)
        self.assertNotIn("sk-1234567890abcdefghij", md)
        self.assertIn("[REDACTED_API_KEY]", md)

    def test_spill_compaction_extracts_head_signals_tail(self) -> None:
        lines = [f"info line {i}" for i in range(1, 101)]
        lines[45] = "ERROR: connection refused with Bearer abcdefghijklmnopqrstuvwxyz"
        compacted = compact_spill_text("\n".join(lines), head_lines=5, tail_lines=5)
        self.assertIn("Compacted Spill Output (100 lines total)", compacted)
        self.assertIn("info line 1", compacted)
        self.assertIn("L46: ERROR: connection refused with Bearer [REDACTED_TOKEN]", compacted)
        self.assertIn("info line 100", compacted)
        self.assertNotIn("info line 60", compacted)

    def test_cli_spill_file_writes_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = Path(tmp) / "raw.log"
            out_path = Path(tmp) / "summary.md"
            raw_path.write_text("\n".join(f"line {i}" for i in range(120)), encoding="utf-8")
            subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "omp_context.py"), "--spill-file", str(raw_path), "--out", str(out_path)],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertTrue(out_path.exists())
            self.assertIn("120 lines total", out_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
