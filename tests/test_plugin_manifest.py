import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from install_plugin import install_plugin
from package_release import build_release_archive

ALLOWED_PLUGIN_JSON_KEYS = {
    "name",
    "description",
    "logo",
    "suggestedPrompts",
    "displayName",
    "version",
    "author",
    "homepage",
    "repository",
    "disabled",
}

BUILTIN_AGENT_NAMES = {"self", "browser", "research", "deepagent", "review-agent"}


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}
    block = "\n".join(lines[1:end_idx])
    meta: dict[str, str] = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith(" ") and not line.startswith("-"):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta


class TestPluginManifest(unittest.TestCase):
    def test_plugin_json_strict_schema(self) -> None:
        data = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        unknown = set(data.keys()) - ALLOWED_PLUGIN_JSON_KEYS
        self.assertEqual(unknown, set(), f"Unknown plugin.json keys: {unknown}")
        self.assertEqual(data["name"], "omp-antigravity")
        self.assertTrue((ROOT / data["logo"]).exists())
        self.assertLessEqual(len(data.get("suggestedPrompts", [])), 3)

    def test_hooks_and_mcp_json(self) -> None:
        hooks = json.loads((ROOT / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("omp-safety-and-loop-guard", hooks)
        mcp = json.loads((ROOT / "mcp_config.json").read_text(encoding="utf-8"))
        self.assertIn("omp-memory", mcp["mcpServers"])

    def test_rules_under_24kb(self) -> None:
        agents_md = ROOT / "rules" / "AGENTS.md"
        self.assertTrue(agents_md.exists())
        self.assertLess(agents_md.stat().st_size, 24_000)

    def test_agents_frontmatter_and_no_builtin_collisions(self) -> None:
        agent_files = list((ROOT / "agents").glob("*.md"))
        self.assertEqual(len(agent_files), 7)
        for f in agent_files:
            text = f.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            self.assertEqual(fm.get("name"), f.stem)
            self.assertNotIn(fm.get("name"), BUILTIN_AGENT_NAMES)
            self.assertEqual(fm.get("subagent"), "true")
            self.assertEqual(fm.get("mainAgent"), "false")
            self.assertIn("tools:", text)

    def test_skills_frontmatter(self) -> None:
        skill_dirs = [p for p in (ROOT / "skills").iterdir() if p.is_dir()]
        self.assertEqual(len(skill_dirs), 12)
        for d in skill_dirs:
            skill_md = d / "SKILL.md"
            self.assertTrue(skill_md.exists(), f"Missing SKILL.md in {d}")
            fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            self.assertEqual(fm.get("name"), d.name)
            self.assertTrue(fm.get("description"))

    def test_install_plugin_roundtrip_and_inplace_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "omp-antigravity"
            install_plugin(ROOT, target)
            self.assertTrue((target / "plugin.json").exists())
            self.assertTrue((target / "hooks.json").exists())
            self.assertTrue((target / "mcp_config.json").exists())
            self.assertTrue((target / "scripts" / "omp_memory_mcp.py").exists())

            # Simulate stale file from an earlier version and re-install in-place
            stale = target / "scripts" / "obsolete_helper.py"
            stale.write_text("# stale", encoding="utf-8")
            install_plugin(ROOT, target)
            self.assertFalse(stale.exists())

    def test_release_archive_build(self) -> None:
        import zipfile
        import hashlib

        with tempfile.TemporaryDirectory() as tmp:
            zip_path, sha_path = build_release_archive(ROOT, Path(tmp))
            self.assertTrue(zip_path.exists())
            self.assertTrue(sha_path.exists())
            expected_digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
            self.assertTrue(sha_path.read_text(encoding="utf-8").startswith(expected_digest))
            with zipfile.ZipFile(zip_path, "r") as zf:
                names = zf.namelist()
            self.assertIn("omp-antigravity/plugin.json", names)
            self.assertIn("omp-antigravity/scripts/omp_memory_mcp.py", names)
            self.assertFalse(any("__pycache__" in n or n.endswith(".pyc") for n in names))


if __name__ == "__main__":
    unittest.main()
