"""Installer / sync script for OMP for Antigravity.

Syncs the runtime plugin bundle to ~/.gemini/config/plugins/omp-antigravity
(or a custom target directory) in-place so running MCP servers holding a CWD
lock on the plugin directory do not block updates on Windows.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

RUNTIME_ITEMS = [
    "plugin.json",
    "mcp_config.json",
    "hooks.json",
    "LICENSE",
    "README.md",
    "CHANGELOG.md",
    "assets",
    "rules",
    "agents",
    "skills",
    "workflows",
    "references",
    "scripts",
]

_IGNORED_NAMES = frozenset({"__pycache__", ".pytest_cache"})


def default_install_dir() -> Path:
    return Path.home() / ".gemini" / "config" / "plugins" / "omp-antigravity"


def validate_json_files(root: Path) -> None:
    for rel in ("plugin.json", "mcp_config.json", "hooks.json"):
        p = root / rel
        if not p.exists():
            raise FileNotFoundError(f"Missing required manifest: {p}")
        json.loads(p.read_text(encoding="utf-8"))


def _sync_dir(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    src_entries = {
        p.name: p
        for p in src.iterdir()
        if p.name not in _IGNORED_NAMES and not p.name.endswith(".pyc")
    }

    # Prune stale entries in destination
    for existing in list(dst.iterdir()):
        if existing.name in _IGNORED_NAMES:
            shutil.rmtree(existing, ignore_errors=True)
            continue
        if existing.name not in src_entries:
            if existing.is_dir():
                shutil.rmtree(existing, ignore_errors=True)
            else:
                try:
                    existing.unlink()
                except OSError:
                    pass

    # Copy/update current entries
    for name, src_item in src_entries.items():
        dst_item = dst / name
        if src_item.is_dir():
            if dst_item.exists() and not dst_item.is_dir():
                dst_item.unlink()
            _sync_dir(src_item, dst_item)
        else:
            if dst_item.exists() and dst_item.is_dir():
                shutil.rmtree(dst_item, ignore_errors=True)
            shutil.copy2(src_item, dst_item)


def install_plugin(source_dir: Path, target_dir: Path) -> Path:
    validate_json_files(source_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    for item in RUNTIME_ITEMS:
        src = source_dir / item
        dst = target_dir / item
        if not src.exists():
            continue
        if src.is_dir():
            _sync_dir(src, dst)
        else:
            shutil.copy2(src, dst)

    validate_json_files(target_dir)
    return target_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install OMP for Antigravity plugin")
    parser.add_argument(
        "--target",
        type=Path,
        default=default_install_dir(),
        help="Target plugin directory (default: ~/.gemini/config/plugins/omp-antigravity)",
    )
    args = parser.parse_args(argv)

    source_dir = Path(__file__).resolve().parent.parent
    installed = install_plugin(source_dir, args.target)
    print(f"Installed omp-antigravity to: {installed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
