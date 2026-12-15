"""Release packager for OMP for Antigravity.

Creates a clean, reproducible zip archive and SHA-256 checksum under dist/
containing the plugin bundle, tests, and documentation, ready for GitHub Releases.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from install_plugin import RUNTIME_ITEMS, validate_json_files

RELEASE_EXTRAS = ["CONTRIBUTING.md", "tests"]
_IGNORED_NAMES = frozenset({"__pycache__", ".pytest_cache", ".DS_Store", "Thumbs.db"})


def collect_release_files(root: Path) -> list[Path]:
    """Return sorted relative file paths to include in a release archive."""
    files: list[Path] = []
    for entry_name in [*RUNTIME_ITEMS, *RELEASE_EXTRAS]:
        target = root / entry_name
        if not target.exists():
            continue
        if target.is_file():
            files.append(target.relative_to(root))
        else:
            for p in sorted(target.rglob("*")):
                if not p.is_file():
                    continue
                if any(part in _IGNORED_NAMES for part in p.parts) or p.suffix == ".pyc":
                    continue
                files.append(p.relative_to(root))
    return sorted(set(files))


def build_release_archive(root: Path, out_dir: Path | None = None) -> tuple[Path, Path]:
    """Package the plugin into dist/omp-antigravity-v<version>.zip + .sha256."""
    validate_json_files(root)
    manifest = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
    version = str(manifest.get("version") or "0.0.0")

    dest_dir = out_dir or (root / "dist")
    dest_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"omp-antigravity-v{version}.zip"
    zip_path = dest_dir / archive_name

    rel_files = collect_release_files(root)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in rel_files:
            arcname = f"omp-antigravity/{rel.as_posix()}"
            zf.write(root / rel, arcname=arcname)

    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    sha_path = dest_dir / f"{archive_name}.sha256"
    sha_path.write_text(f"{digest}  {archive_name}\n", encoding="utf-8")
    return zip_path, sha_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build GitHub release zip for OMP for Antigravity")
    parser.add_argument("--out-dir", type=Path, help="Output directory (default: ./dist)")
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parent.parent
    zip_path, sha_path = build_release_archive(root, args.out_dir)
    print(f"Built release archive: {zip_path}")
    print(f"SHA-256 checksum:      {sha_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
