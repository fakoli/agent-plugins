from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"


class PluginCatalogTests(unittest.TestCase):
    def test_marketplace_entries_resolve_to_matching_plugins(self) -> None:
        catalog = json.loads(MARKETPLACE.read_text(encoding="utf-8"))

        self.assertEqual(len(catalog["plugins"]), len({entry["name"] for entry in catalog["plugins"]}))
        for entry in catalog["plugins"]:
            self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
            if entry["source"]["source"] == "url":
                self.assertEqual(entry["name"], "repo-graph")
                self.assertEqual(entry["source"]["url"], "https://github.com/fakoli/repo-graph.git")
                self.assertRegex(entry["source"]["ref"], r"^v\d+\.\d+\.\d+$")
                self.assertRegex(entry["source"].get("sha", ""), r"^[0-9a-f]{40}$")
                self.assertFalse((ROOT / "plugins" / "repo-graph").exists())
                continue
            plugin = ROOT / entry["source"]["path"].removeprefix("./")
            manifest_path = plugin / ".codex-plugin" / "plugin.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

            self.assertEqual(manifest["name"], entry["name"])
            self.assertEqual(entry["source"]["source"], "local")
            self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
            self.assertTrue((plugin / "skills").is_dir())

    def test_claude_marketplace_mirrors_codex_catalog(self) -> None:
        codex = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        claude = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))

        self.assertEqual(claude["name"], codex["name"])
        self.assertEqual([p["name"] for p in claude["plugins"]], [p["name"] for p in codex["plugins"]])
        for codex_entry, claude_entry in zip(codex["plugins"], claude["plugins"]):
            source = codex_entry["source"]
            if source["source"] == "url":
                self.assertEqual(claude_entry["source"]["repo"], "fakoli/repo-graph")
                self.assertEqual(claude_entry["source"]["ref"], source["ref"])
                self.assertEqual(claude_entry["source"]["sha"], source["sha"])
                continue
            self.assertEqual(claude_entry["source"], source["path"])
            plugin = ROOT / source["path"].removeprefix("./")
            codex_manifest = json.loads((plugin / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
            claude_manifest = json.loads((plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
            for field in ("name", "version", "description"):
                self.assertEqual(claude_manifest[field], codex_manifest[field], plugin)

    def test_anvil_delivery_distributes_both_skills_across_hosts(self) -> None:
        plugin = ROOT / "plugins" / "anvil-delivery"
        manifests = [
            json.loads((plugin / f".{host}-plugin" / "plugin.json").read_text(encoding="utf-8"))
            for host in ("codex", "claude", "antigravity")
        ]
        for field in ("name", "version", "description"):
            self.assertEqual(len({manifest[field] for manifest in manifests}), 1, field)

        skill_root = (plugin / manifests[0]["skills"]).resolve()
        self.assertEqual(skill_root, (plugin / "skills").resolve())
        for skill in ("anvil-continuous-delivery", "anvil-swarm"):
            self.assertTrue((skill_root / skill / "SKILL.md").is_file(), skill)

    def test_skills_have_complete_frontmatter_and_ui_prompts(self) -> None:
        catalog = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        plugin_names = {entry["name"] for entry in catalog["plugins"] if entry["source"]["source"] == "local"}
        skills = (
            skill
            for plugin_name in plugin_names
            for skill in (ROOT / "plugins" / plugin_name / "skills").iterdir()
            if skill.is_dir()
        )

        for skill in skills:
            skill_text = (skill / "SKILL.md").read_text(encoding="utf-8")
            ui_text = (skill / "agents" / "openai.yaml").read_text(encoding="utf-8")

            self.assertTrue(skill_text.startswith("---\n"), skill)
            self.assertNotIn("[TODO:", skill_text, skill)
            self.assertIn(f"name: {skill.name}", skill_text, skill)
            self.assertIn(f"${skill.name}", ui_text, skill)

    def test_operational_skills_keep_adversarial_safety_gates(self) -> None:
        skills = ROOT / "plugins"
        gpu = (
            skills
            / "host-operations"
            / "skills"
            / "windows-gpu-lane-hygiene"
            / "SKILL.md"
        ).read_text(encoding="utf-8")
        credential = (
            skills
            / "host-operations"
            / "skills"
            / "credential-source-diagnostics"
            / "SKILL.md"
        ).read_text(encoding="utf-8")
        intake = (
            skills
            / "workflow-intake"
            / "skills"
            / "external-procedure-intake"
            / "SKILL.md"
        ).read_text(encoding="utf-8")
        workspace = (
            skills
            / "workspace-coordination"
            / "skills"
            / "multi-repository-workspace-coordination"
            / "SKILL.md"
        ).read_text(encoding="utf-8")

        self.assertIn("explicit human gate", gpu)
        self.assertIn("Do not display `docker compose config`", credential)
        self.assertIn("never print, log, hash, partially reveal", credential)
        self.assertIn("exact commit/revision or content hash", intake)
        self.assertIn("Stop for a human gate", intake)
        self.assertIn("failure rather than treating cached remote state as current", workspace)
        self.assertIn("Do not reset, checkout,", workspace)

    def test_swarm_ops_distributes_across_all_hosts(self) -> None:
        plugin = ROOT / "plugins" / "swarm-ops"
        manifests = [
            json.loads((plugin / f".{host}-plugin" / "plugin.json").read_text(encoding="utf-8"))
            for host in ("codex", "claude", "antigravity")
        ]
        for field in ("name", "version", "description"):
            self.assertEqual(len({manifest[field] for manifest in manifests}), 1, field)

        skill_root = (plugin / manifests[0]["skills"]).resolve()
        self.assertEqual(skill_root, (plugin / "skills").resolve())
        skill_path = skill_root / "swarm-ops" / "SKILL.md"
        self.assertTrue(skill_path.is_file())
        skill_text = skill_path.read_text(encoding="utf-8")
        self.assertIn("Tier Worker Models by Role", skill_text)
        self.assertIn("Fail-Fast, Non-Duplicative Review Gating", skill_text)
        self.assertIn("File-by-Reference Board Discipline", skill_text)


if __name__ == "__main__":
    unittest.main()
