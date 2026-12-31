import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
CLI = PLUGIN_ROOT / "scripts" / "layout_eval.py"


def run_eval(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestLayoutEvalCLI(unittest.TestCase):
    def _write(self, root: Path, name: str, content: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_rubric_json_and_text(self) -> None:
        res = run_eval("rubric", "--system", "material-3", "--json")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["max_total"], 100)
        self.assertEqual(len(data["dimensions"]), 5)
        self.assertEqual(sum(d["max_points"] for d in data["dimensions"]), 100)
        self.assertEqual(data["severity_penalties"], {"P0": 10, "P1": 5, "P2": 2, "P3": 1})

        txt = run_eval("rubric")
        self.assertEqual(txt.returncode, 0, msg=txt.stderr)
        self.assertIn("Exemplary", txt.stdout)

    def test_apple_hig_clean_vs_defective(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clean = self._write(
                root,
                "clean.swift",
                "struct ViewA {\n  @Environment(\\.horizontalSizeClass) var sizeClass\n  var body: some View { Text(\"Hi\").padding(.leading, 16) }\n}\n",
            )
            bad = self._write(
                root,
                "bad.swift",
                "let tvOS = true\nlet topInset = 24\nlet leadingInset = 40\n"
                "let visionOS = true\nHStack(spacing: 8) {\n"
                "  if UIDevice.current.userInterfaceIdiom == .pad {\n"
                "    Button(\"Go\") {}.ignoresSafeArea()\n"
                "    Text(\"Hi\").padding(.left, 8)\n  }\n}\n",
            )
            clean_data = json.loads(run_eval("scan", "--system", "apple-hig", str(clean), "--json").stdout)
            bad_data = json.loads(run_eval("scan", "--system", "apple-hig", str(bad), "--json").stdout)

            self.assertEqual(clean_data["total_score"], 100)
            self.assertEqual(clean_data["findings"], [])
            bad_ids = {f["rule_id"] for f in bad_data["findings"]}
            self.assertTrue(
                {
                    "apple-hig:device-idiom-branching",
                    "apple-hig:ignores-safe-area-interactive",
                    "apple-hig:physical-alignment",
                    "apple-hig:tvos-safe-zone",
                    "apple-hig:visionos-button-spacing",
                }.issubset(bad_ids),
                msg=f"Missing expected Apple rules: {bad_ids}",
            )
            self.assertLess(bad_data["total_score"], 75)

    def test_material_3_clean_vs_defective(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clean = self._write(
                root,
                "clean.html",
                '<main dir="rtl" style="padding-inline-start: 16px;">'
                '<button style="min-height: 48px; min-width: 48px;">Go</button>'
                '<video dir="ltr"></video>'
                '<section data-pane="1"></section><section data-pane="2"></section></main>\n',
            )
            bad = self._write(
                root,
                "bad.html",
                '<div dir="rtl" class="dialog" data-density="-2" style="margin-left: 12px;">'
                '<button style="min-height: 36px;">X</button>'
                '<video></video>'
                '<div data-pane="1"></div><div data-pane="2"></div>'
                '<div data-pane="3"></div><div data-pane="4"></div></div>\n',
            )
            clean_data = json.loads(run_eval("scan", "--system", "material-3", str(clean), "--json").stdout)
            bad_data = json.loads(run_eval("scan", "--system", "material-3", str(bad), "--json").stdout)

            self.assertEqual(clean_data["total_score"], 100)
            bad_ids = {f["rule_id"] for f in bad_data["findings"]}
            self.assertTrue(
                {
                    "material-3:touch-target-floor",
                    "material-3:high-density-overlay",
                    "material-3:rtl-physical-spacing",
                    "material-3:rtl-media-unpinned",
                    "material-3:exceeds-three-panes",
                }.issubset(bad_ids),
                msg=f"Missing expected M3 rules: {bad_ids}",
            )

    def test_fluent_2_clean_vs_defective(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clean = self._write(
                root,
                "clean.css",
                ".btn { min-height: 44px; padding: 12px 16px; }\n"
                ".grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }\n"
                "@media (min-width: 640px) { .grid { gap: 24px; } }\n"
                "@media (min-width: 1024px) { .grid { gap: 32px; } }\n",
            )
            bad = self._write(
                root,
                "bad.css",
                ".btn { min-height: 32px; padding: 15px; }\n"
                ".tok { gap: var(--size440); }\n"
                "@media (max-width: 638px) { .a { padding: 8px; } }\n"
                "@media (min-width: 640px) { .a { padding: 16px; } }\n",
            )
            clean_data = json.loads(run_eval("scan", "--system", "fluent-2", str(clean), "--json").stdout)
            bad_data = json.loads(run_eval("scan", "--system", "fluent-2", str(bad), "--json").stdout)

            self.assertEqual(clean_data["total_score"], 100)
            bad_ids = {f["rule_id"] for f in bad_data["findings"]}
            self.assertTrue(
                {
                    "fluent-2:invalid-spacing-token",
                    "fluent-2:off-ramp-spacing",
                    "fluent-2:touch-target-floor",
                    "fluent-2:breakpoint-dead-zone",
                }.issubset(bad_ids),
                msg=f"Missing expected Fluent rules: {bad_ids}",
            )

    def test_carbon_clean_vs_defective(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clean = self._write(
                root,
                "clean.scss",
                ".page { display: grid; grid-template-columns: repeat(16, 1fr); gap: 16px; padding: 24px; }\n"
                "@media (min-width: 1056px) { .page { padding: 32px; } }\n",
            )
            bad = self._write(
                root,
                "bad.scss",
                ".bad { padding: $spacing-00; margin: 18px; width: 1200px; }\n"
                ".card { margin-bottom: 16px; }\n"
                ".grid { display: grid; grid-template-columns: repeat(12, 1fr); }\n"
                "@media (min-width: 768px) { .grid { padding: 16px; } }\n",
            )
            clean_data = json.loads(run_eval("scan", "--system", "carbon", str(clean), "--json").stdout)
            bad_data = json.loads(run_eval("scan", "--system", "carbon", str(bad), "--json").stdout)

            self.assertEqual(clean_data["total_score"], 100)
            bad_ids = {f["rule_id"] for f in bad_data["findings"]}
            self.assertTrue(
                {
                    "carbon:invalid-spacing-token",
                    "carbon:off-scale-spacing",
                    "carbon:wrong-breakpoints",
                    "carbon:twelve-column-grid",
                    "carbon:child-margin-instead-of-stack",
                    "univ:fixed-width-overflow",
                }.issubset(bad_ids),
                msg=f"Missing expected Carbon rules: {bad_ids}",
            )

    def test_ant_design_clean_vs_defective(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clean = self._write(
                root,
                "clean.tsx",
                "export const App = () => (\n"
                "  <Layout><Sider width={208} /><Row gutter={16}>\n"
                "    <Col xs={24} md={12}>A</Col><Col xs={24} md={12}>B</Col>\n"
                "  </Row></Layout>\n);\n",
            )
            bad = self._write(
                root,
                "bad.tsx",
                "const css = `.g { display: grid; grid-template-columns: 1fr 1fr; padding: 13px; }`;\n"
                "export const App = () => (\n"
                "  <Layout><Sider width=\"20%\" /><Row gutter={15}>\n"
                "    <div>Bad</div><Col span={4}>1</Col><Col span={4}>2</Col>\n"
                "    <Col span={4}>3</Col><Col span={4}>4</Col><Col span={4}>5</Col>\n"
                "  </Row></Layout>\n);\n",
            )
            clean_data = json.loads(run_eval("scan", "--system", "ant-design", str(clean), "--json").stdout)
            bad_data = json.loads(run_eval("scan", "--system", "ant-design", str(bad), "--json").stdout)

            self.assertEqual(clean_data["total_score"], 100)
            bad_ids = {f["rule_id"] for f in bad_data["findings"]}
            self.assertTrue(
                {
                    "ant-design:odd-px-value",
                    "ant-design:row-non-col-child",
                    "ant-design:too-many-cols-in-row",
                    "ant-design:percent-width-sider",
                    "ant-design:missing-grid-min-width-zero",
                    "univ:missing-responsive-rules",
                }.issubset(bad_ids),
                msg=f"Missing expected Ant Design rules: {bad_ids}",
            )

    def test_compare_variants_ranking(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = self._write(root, "variant_a.css", ".x { padding: $spacing-00; width: 1200px; }\n")
            b = self._write(root, "variant_b.css", ".x { padding: 16px; max-width: 1200px; }\n")
            res = run_eval("compare-variants", "--system", "carbon", str(a), str(b), "--json")
            self.assertEqual(res.returncode, 0, msg=res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["winner"], str(b))
            self.assertTrue(payload["winner_eligible"])
            self.assertGreater(payload["rankings"][0]["total_score"], payload["rankings"][1]["total_score"])

    def test_text_outputs_errors_and_max_dimension_precision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            btn = self._write(
                root,
                "btn.css",
                ".button { max-width: 32px; max-height: 32px; min-width: 48px; min-height: 48px; }\n",
            )
            bad = self._write(root, "bad.css", ".btn { min-height: 32px; padding: 15px; }\n")

            scan_m3 = json.loads(run_eval("scan", "--system", "material-3", str(btn), "--json").stdout)
            self.assertEqual(scan_m3["total_score"], 100, msg=scan_m3["findings"])
            scan_f2 = json.loads(run_eval("scan", "--system", "fluent-2", str(btn), "--json").stdout)
            self.assertEqual(scan_f2["total_score"], 100, msg=scan_f2["findings"])

            scan_txt = run_eval("scan", "--system", "fluent-2", str(bad))
            self.assertEqual(scan_txt.returncode, 0, msg=scan_txt.stderr)
            self.assertIn("## Layout Eval — `fluent-2`", scan_txt.stdout)
            self.assertIn("### Findings", scan_txt.stdout)

            cmp_txt = run_eval("compare-variants", "--system", "fluent-2", str(btn), str(bad))
            self.assertEqual(cmp_txt.returncode, 0, msg=cmp_txt.stderr)
            self.assertIn("## Variant Comparison — `fluent-2`", cmp_txt.stdout)
            self.assertIn("Top-ranked:", cmp_txt.stdout)

            missing = run_eval("scan", "--system", "fluent-2", str(root / "nope.css"))
            self.assertNotEqual(missing.returncode, 0)

            too_few = run_eval("compare-variants", "--system", "fluent-2", str(btn))
            self.assertNotEqual(too_few.returncode, 0)

            fr_grid = self._write(root, "fr_grid.css", ".g { grid-template-columns: 1fr 1fr; gap: 16px; }\n")
            fr_data = json.loads(run_eval("scan", "--system", "fluent-2", str(fr_grid), "--json").stdout)
            fr_ids = {f["rule_id"] for f in fr_data["findings"]}
            self.assertIn("univ:missing-responsive-rules", fr_ids)

            single_col = self._write(root, "single.css", ".g { grid-template-columns: 1fr; gap: 16px; }\n")
            single_data = json.loads(run_eval("scan", "--system", "fluent-2", str(single_col), "--json").stdout)
            self.assertEqual(single_data["findings"], [])


if __name__ == "__main__":
    unittest.main()
