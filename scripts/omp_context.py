"""Context handoff and log spill compaction helper for OMP for Antigravity.

Inspired by OMP's generateHandoff (compaction.ts) and tool-protection.ts.
Generates concise, secret-redacted stage handoff markdown files and compacts
oversized logs/diffs for scratch offloading without bloating active context.
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from omp_memory_db import sanitize_text

_SIGNAL_LINE_RE = re.compile(r"(?i)\b(?:error|exception|traceback|failed|fatal|warning|assert|panic)\b")


def build_handoff_markdown(
    objective: str,
    stage: str,
    decisions: list[str],
    files: list[str],
    completed: list[str],
    remaining: list[str],
    verification: str,
) -> str:
    """Render a structured, sanitized stage-boundary handoff document."""
    ts = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
    lines = [
        f"# OMP Stage Handoff — {sanitize_text(stage)}",
        f"_Generated: {ts}_",
        "",
        "## Objective",
        sanitize_text(objective),
        "",
        "## Key Decisions & Findings",
        *([f"- {sanitize_text(d)}" for d in decisions] or ["- (none)"]),
        "",
        "## Active Files & Symbols",
        *([f"- `{sanitize_text(f)}`" for f in files] or ["- (none)"]),
        "",
        "## Completed Steps",
        *([f"- [x] {sanitize_text(c)}" for c in completed] or ["- (none)"]),
        "",
        "## Remaining Steps",
        *([f"- [ ] {sanitize_text(r)}" for r in remaining] or ["- (none)"]),
        "",
        "## Verification Criteria",
        sanitize_text(verification) if verification else "(not specified)",
        "",
    ]
    return "\n".join(lines)


def compact_spill_text(raw_text: str, head_lines: int = 25, tail_lines: int = 40, max_signals: int = 30) -> str:
    """Compact an oversized log/output keeping head, diagnostic signal lines, and tail."""
    lines = raw_text.splitlines()
    total = len(lines)
    if total <= head_lines + tail_lines:
        return "\n".join(sanitize_text(line) for line in lines)

    head = [sanitize_text(line) for line in lines[:head_lines]]
    tail_start = total - tail_lines
    tail = [sanitize_text(line) for line in lines[tail_start:]]

    signals: list[str] = []
    for idx in range(head_lines, tail_start):
        if _SIGNAL_LINE_RE.search(lines[idx]):
            signals.append(f"L{idx + 1}: {sanitize_text(lines[idx])}")
            if len(signals) >= max_signals:
                break

    parts = [
        f"# Compacted Spill Output ({total} lines total)",
        "",
        f"## Head (lines 1..{head_lines})",
        "```text",
        *head,
        "```",
    ]
    if signals:
        parts.extend(["", f"## Diagnostic Signal Lines ({len(signals)} sampled)", "```text", *signals, "```"])
    parts.extend(
        [
            "",
            f"## Tail (lines {tail_start + 1}..{total})",
            "```text",
            *tail,
            "```",
            "",
        ]
    )
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate an OMP stage-boundary handoff or compact a spill log")
    parser.add_argument("--spill-file", help="Path to an oversized log/diff file to compact")
    parser.add_argument("--objective", help="Objective for stage handoff")
    parser.add_argument("--stage", help="Current stage name for stage handoff")
    parser.add_argument("--decision", action="append", default=[])
    parser.add_argument("--file", action="append", default=[])
    parser.add_argument("--completed", action="append", default=[])
    parser.add_argument("--remaining", action="append", default=[])
    parser.add_argument("--verification", default="")
    parser.add_argument("--out", help="Optional output file path")
    args = parser.parse_args(argv)

    if args.spill_file:
        raw = Path(args.spill_file).read_text(encoding="utf-8", errors="replace")
        md = compact_spill_text(raw)
    elif args.objective and args.stage:
        md = build_handoff_markdown(
            objective=args.objective,
            stage=args.stage,
            decisions=args.decision,
            files=args.file,
            completed=args.completed,
            remaining=args.remaining,
            verification=args.verification,
        )
    else:
        parser.error("Provide either --spill-file or both --objective and --stage.")

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        print(f"Wrote context artifact to {out_path}")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
