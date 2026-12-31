import json
import subprocess
import sys
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
CLI = PLUGIN_ROOT / "scripts" / "layout_ref.py"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestLayoutRefCLI(unittest.TestCase):
    def test_validate_passes(self) -> None:
        res = run_cli("validate")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("OK: validated 5 systems, 48 reference entries, 46 offline docs", res.stdout)

    def test_all_skills_have_openai_yaml_and_eval_cli(self) -> None:
        self.assertTrue((PLUGIN_ROOT / "scripts" / "layout_eval.py").is_file())
        skills = [p for p in (PLUGIN_ROOT / "skills").iterdir() if p.is_dir()]
        self.assertEqual(len(skills), 7)
        for skill in skills:
            ui_path = skill / "agents" / "openai.yaml"
            self.assertTrue(ui_path.is_file(), msg=f"Missing {ui_path}")
            self.assertIn(f"${skill.name}", ui_path.read_text(encoding="utf-8"))

    def test_tri_dot_manifests_and_no_root_manifest(self) -> None:
        self.assertFalse((PLUGIN_ROOT / "plugin.json").exists(), msg="Root plugin.json must be removed")
        manifests = [
            PLUGIN_ROOT / ".antigravity-plugin" / "plugin.json",
            PLUGIN_ROOT / ".claude-plugin" / "plugin.json",
            PLUGIN_ROOT / ".codex-plugin" / "plugin.json",
        ]
        parsed = [json.loads(p.read_text(encoding="utf-8")) for p in manifests]
        self.assertEqual(len({m["name"] for m in parsed}), 1)
        self.assertEqual(len({m["version"] for m in parsed}), 1)
        self.assertTrue((PLUGIN_ROOT / parsed[0]["logo"]).is_file())
        self.assertEqual(parsed[2]["skills"], "./skills/")

    def test_index_is_token_efficient(self) -> None:
        res = run_cli("index")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        est_tokens = len(res.stdout) // 4
        self.assertLess(est_tokens, 2000, msg=f"Tier-0 index too large: ~{est_tokens} tokens")
        for system in ("apple-hig:", "material-3:", "fluent-2:", "carbon:", "ant-design:"):
            self.assertIn(system, res.stdout)

        sys_res = run_cli("index", "--system", "fluent-2")
        self.assertEqual(sys_res.returncode, 0, msg=sys_res.stderr)
        self.assertLess(len(sys_res.stdout) // 4, 450)

    def test_docs_and_doc_reader(self) -> None:
        docs_res = run_cli("docs", "--json")
        self.assertEqual(docs_res.returncode, 0, msg=docs_res.stderr)
        docs = json.loads(docs_res.stdout)
        self.assertEqual(len(docs), 46)
        for d in docs:
            self.assertLess(d["est_tokens"], 1400, msg=f"{d['path']} exceeds 1400 tokens")

        by_id = run_cli("doc", "material-3:density")
        self.assertEqual(by_id.returncode, 0, msg=by_id.stderr)
        self.assertIn("48×48", by_id.stdout)
        self.assertFalse(by_id.stdout.startswith("---"), msg="Frontmatter should be stripped by default")

        by_slug = run_cli("doc", "apple-hig/right-to-left", "--section", "Mirroring")
        self.assertEqual(by_slug.returncode, 0, msg=by_slug.stderr)
        self.assertIn("SF Symbols", by_slug.stdout)

        by_custom = run_cli("doc", "apple-hig/right-to-left", "--section", "Complex Custom Icons")
        self.assertEqual(by_custom.returncode, 0, msg=by_custom.stderr)
        self.assertIn("speaker.slash.fill", by_custom.stdout)

        authoring = run_cli("doc", "cross-system/authoring-offline-reference-plugins")
        self.assertEqual(authoring.returncode, 0, msg=authoring.stderr)
        self.assertIn("Progressive Disclosure", authoring.stdout)

        rubric = run_cli("doc", "cross-system/evaluation-rubric")
        self.assertEqual(rubric.returncode, 0, msg=rubric.stderr)
        self.assertIn("Five Dimensions", rubric.stdout)

    def test_single_entry_compact_is_token_efficient(self) -> None:
        res = run_cli("get", "material-3:canonical-list-detail")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertLess(len(res.stdout) // 4, 420)
        self.assertIn("Back button", res.stdout)

    def test_code_and_json_formats(self) -> None:
        code_res = run_cli("get", "ant-design:grid-breakpoints", "--format", "code")
        self.assertEqual(code_res.returncode, 0, msg=code_res.stderr)
        self.assertIn("```tsx", code_res.stdout)

        json_res = run_cli("get", "fluent-2:spacing-ramp", "--format", "json")
        self.assertEqual(json_res.returncode, 0, msg=json_res.stderr)
        parsed = json.loads(json_res.stdout)
        self.assertEqual(parsed["id"], "fluent-2:spacing-ramp")

    def test_tokens_section_lookup(self) -> None:
        res = run_cli("tokens", "carbon", "--section", "spacing_scale")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        parsed = json.loads(res.stdout)
        self.assertEqual(len(parsed["spacing_scale"]), 13)
        self.assertEqual(parsed["spacing_scale"][0]["token"], "$spacing-01")
        self.assertEqual(parsed["spacing_scale"][-1]["px"], 160)

        ant_bp = run_cli("tokens", "ant-design", "--section", "breakpoints")
        self.assertEqual(ant_bp.returncode, 0, msg=ant_bp.stderr)
        self.assertEqual(len(json.loads(ant_bp.stdout)["breakpoints"]["tiers"]), 7)

    def test_search_and_compare_including_rtl(self) -> None:
        search_res = run_cli("search", "safe area", "--limit", "3")
        self.assertEqual(search_res.returncode, 0, msg=search_res.stderr)
        self.assertIn("apple-hig:guides-safe-areas", search_res.stdout)

        for topic in ("spacing", "breakpoints", "grid", "touch-targets", "adaptation", "rtl"):
            cmp_res = run_cli("compare", topic)
            self.assertEqual(cmp_res.returncode, 0, msg=cmp_res.stderr)
            for sys_id in ("apple-hig", "material-3", "fluent-2", "carbon", "ant-design"):
                self.assertIn(f"`{sys_id}`", cmp_res.stdout)

    def test_full_format_raw_doc_category_and_error_exits(self) -> None:
        full_res = run_cli("get", "material-3:canonical-list-detail", "--format", "full")
        self.assertEqual(full_res.returncode, 0, msg=full_res.stderr)
        self.assertIn("When to use:", full_res.stdout)
        self.assertIn("Source:", full_res.stdout)

        raw_res = run_cli("doc", "material-3:density", "--raw")
        self.assertEqual(raw_res.returncode, 0, msg=raw_res.stderr)
        self.assertTrue(raw_res.stdout.startswith("---\n"))

        cat_res = run_cli("index", "--category", "breakpoints", "--json")
        self.assertEqual(cat_res.returncode, 0, msg=cat_res.stderr)
        cat_rows = json.loads(cat_res.stdout)
        self.assertTrue(cat_rows)
        self.assertTrue(all(r["category"] == "breakpoints" for r in cat_rows))

        for bad_args in (
            ("get", "apple-hig:does-not-exist"),
            ("doc", "apple-hig/does-not-exist"),
            ("doc", "apple-hig/right-to-left", "--section", "No Such Heading"),
            ("compare", "no-such-topic"),
        ):
            res = run_cli(*bad_args)
            self.assertNotEqual(res.returncode, 0, msg=f"Expected failure for {bad_args}")


if __name__ == "__main__":
    unittest.main()
