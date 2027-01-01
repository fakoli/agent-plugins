from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"


class PluginCatalogTests(unittest.TestCase):
    def test_marketplace_entries_resolve_to_matching_plugins(self) -> None:
        catalog = json.loads(MARKETPLACE.read_text(encoding="utf-8"))

        names = [entry["name"] for entry in catalog["plugins"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertIn("codex-board", names)
        self.assertIn("review-repeatability", names)
        for entry in catalog["plugins"]:
            self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
            if entry["name"] == "codex-board":
                self.assertEqual(entry["source"], {
                    "source": "url",
                    "url": "https://github.com/fakoli/codex-board.git",
                    "sha": "b2a7329bbd77c05e1fb2901eae92706719e134f0",
                })
                self.assertEqual(entry["category"], "Productivity")
                self.assertEqual(entry["policy"], {"installation": "AVAILABLE", "authentication": "ON_INSTALL"})
                self.assertFalse((ROOT / "plugins" / "codex-board").exists())
                continue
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

    def test_claude_marketplace_mirrors_shared_plugins(self) -> None:
        codex = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        claude = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))

        self.assertEqual(claude["name"], codex["name"])
        codex_entries = [entry for entry in codex["plugins"] if entry["name"] != "codex-board"]
        self.assertEqual([p["name"] for p in claude["plugins"]], [p["name"] for p in codex_entries])
        for codex_entry, claude_entry in zip(codex_entries, claude["plugins"]):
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

    def test_layout_systems_distributes_all_skills_and_eval_cli(self) -> None:
        plugin = ROOT / "plugins" / "layout-systems"
        manifests = [
            json.loads((plugin / f".{host}-plugin" / "plugin.json").read_text(encoding="utf-8"))
            for host in ("codex", "claude", "antigravity")
        ]
        for field in ("name", "version", "description"):
            self.assertEqual(len({manifest[field] for manifest in manifests}), 1, field)

        skill_root = (plugin / manifests[0]["skills"]).resolve()
        self.assertEqual(skill_root, (plugin / "skills").resolve())
        for skill in (
            "layout-systems",
            "layout-eval",
            "apple-hig-layout",
            "material-3-layout",
            "fluent-2-layout",
            "carbon-layout",
            "ant-design-layout",
        ):
            self.assertTrue((skill_root / skill / "SKILL.md").is_file(), skill)
        self.assertTrue((plugin / "scripts" / "layout_ref.py").is_file())
        self.assertTrue((plugin / "scripts" / "layout_eval.py").is_file())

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


if __name__ == "__main__":
    unittest.main()
