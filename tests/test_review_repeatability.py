"""Black-box tests for the offline review repeatability report CLI."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugins" / "review-repeatability" / "skills" / "review-repeatability"
REPORT = SKILL / "scripts" / "report.py"
EXAMPLE = SKILL / "assets" / "example.json"


def cells_for(html, label):
    match = re.search(
        r'<tr><th scope="row">' + re.escape(label) + r'</th>(.*?)</tr>',
        html,
        re.S,
    )
    if not match:
        raise AssertionError(f"missing row {label!r}")
    return re.findall(r"<td[^>]*>(.*?)</td>", match.group(1), re.S)


class ReportCliTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.work = Path(workspace.name)

    def invoke(self, payload, destination="report.html"):
        card = self.work / "card.json"
        text = payload if isinstance(payload, str) else json.dumps(payload)
        card.write_text(text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-I", "-B", str(REPORT), card.name, "--public", destination],
            cwd=self.work, capture_output=True, text=True,
        )

    def render(self, payload, destination="report.html"):
        process = self.invoke(payload, destination)
        self.assertEqual(process.returncode, 0, process.stderr)
        return (self.work / destination).read_text(encoding="utf-8")

    def test_deterministic_self_contained_report_and_scores(self):
        sample = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        html = self.render(sample)
        self.assertEqual(html, self.render(sample, "second.html"))
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("<style>", html)
        self.assertIn("default-src 'none'", html)
        for external in ("<script", "<link", "src=", "<iframe", "<img"):
            self.assertNotIn(external, html.lower())

        self.assertIn(
            "1 of 4 fresh attempts returned every original issue as a fix. "
            "4 of 4 produced valid reviews.",
            html,
        )
        self.assertEqual(cells_for(html, "A"), ["2", "0", "0", "0", "103.5 s", "95.0–112.0 s"])
        self.assertEqual(cells_for(html, "B"), ["2", "0", "1", "2", "94.0 s", "85.0–103.0 s"])
        self.assertEqual(cells_for(html, "A · 2"), ["Complete", "95.0 s", "3", "2/3", "3/3", "Fix", "Absent", "Fix"])
        self.assertEqual(cells_for(html, "B · 3"), ["Complete", "85.0 s", "2", "2/3", "1/3", "Fix", "Fix", "Minor"])
        self.assertEqual(cells_for(html, "A · 5"), ["Complete", "112.0 s", "2", "2/3", "1/3", "Fix", "Fix", "Dropped"])

    def test_equal_fix_counts_do_not_hide_missing_ids(self):
        card = {
            "reference": [1, 2],
            "documented": [],
            "runs": [
                {"group": "A", "seconds": 10, "fix": [1], "minor": []},
                {"group": "A", "seconds": 20, "fix": [2], "minor": []},
            ],
        }
        html = self.render(card)
        self.assertIn(
            "0 of 2 fresh attempts returned every original issue as a fix. "
            "2 of 2 produced valid reviews.",
            html,
        )
        self.assertEqual(cells_for(html, "A"), ["2", "0", "0", "0", "15.0 s", "10.0–20.0 s"])
        self.assertEqual(cells_for(html, "A · 1"), ["Complete", "10.0 s", "1", "1/2", "—", "Fix", "Absent"])
        self.assertEqual(cells_for(html, "A · 2"), ["Complete", "20.0 s", "1", "1/2", "—", "Absent", "Fix"])
        self.assertEqual(cells_for(html, "I1 · A"), ["Original", "1", "0", "0", "1"])
        self.assertEqual(cells_for(html, "I2 · A"), ["Original", "1", "0", "0", "1"])

    def test_anchor_excluded_and_partial_limit_shown_out_of_score(self):
        card = {
            "reference": [1, 2],
            "documented": [1],
            "runs": [
                {"group": "A", "seconds": 10, "fix": [1, 2], "minor": [], "anchor": True},
                {"group": "A", "seconds": 20, "invalid": True, "reason": "limit", "fix": [1, 2], "minor": [9]},
                {"group": "A", "seconds": 30, "fix": [1, 2], "minor": [], "proposed": [1, 2, 3]},
            ],
        }
        html = self.render(card)
        self.assertIn("Invalid attempts present", html)
        self.assertIn(
            "1 of 2 fresh attempts returned every original issue as a fix. "
            "1 of 2 produced valid reviews.",
            html,
        )
        self.assertEqual(cells_for(html, "A"), ["1", "1", "1", "1", "30.0 s", "—"])
        self.assertEqual(cells_for(html, "A · 1")[0], "Original")
        self.assertEqual(cells_for(html, "A · 2")[0], "Output limit")
        self.assertEqual(cells_for(html, "A · 2")[2], "2")
        self.assertNotIn("I9 · A", html)
        self.assertEqual(cells_for(html, "I3 · A"), ["Other", "0", "0", "1", "0"])
        self.assertEqual(cells_for(html, "I1 · A"), ["Original + Documented", "1", "0", "0", "0"])
        self.assertEqual(cells_for(html, "I2 · A"), ["Original", "1", "0", "0", "0"])

    def test_no_valid_attempts(self):
        html = self.render({"reference": [1], "documented": [], "runs": [
            {"group": "B", "seconds": 20, "invalid": True, "reason": "timeout"},
            {"group": "C", "seconds": 5, "invalid": True},
        ]})
        self.assertEqual(cells_for(html, "B"), ["0", "1", "0", "0", "—", "—"])
        self.assertIn("No valid fresh reviews yet.", html)
        self.assertEqual(cells_for(html, "C · 2")[0], "Invalid")
        self.assertEqual(cells_for(html, "B · 1"), ["Timeout", "20.0 s", "—", "—", "—", "—"])

    def test_private_fields_and_bad_values_refused_without_echo_or_output(self):
        runner = {"group": "A", "seconds": 10, "fix": [1], "minor": []}
        base = {"reference": [1], "documented": [], "runs": [runner]}
        private_marker = "PRIVATE_SENTINEL_42"
        cases = [
            {**base, "label_key": private_marker},
            {**base, "runs": []},
            {**base, "runs": [runner] * 201},
            {**base, "reference": [1, 1]},
            '{"reference":[1],"documented":[],"runs":'
            '[{"group":"A","group":"B","seconds":10,"fix":[1],"minor":[]}]}',
            "{",
        ]
        for patch in (
            {"reviewer": private_marker}, {"group": private_marker},
            {"seconds": True}, {"seconds": float("nan")}, {"seconds": 0},
            {"fix": [1, 1]}, {"minor": [1]}, {"proposed": ["1"]},
            {"anchor": True, "invalid": True}, {"anchor": True, "fix": [2]},
            {"invalid": True, "reason": private_marker},
            {"invalid": True, "reason": "invalid"}, {"invalid": True, "reason": None},
        ):
            cases.append({**base, "runs": [{**runner, **patch}]})
        for index, payload in enumerate(cases):
            with self.subTest(case=index):
                destination = f"refused-{index}.html"
                process = self.invoke(payload, destination)
                self.assertNotEqual(process.returncode, 0)
                self.assertIn("Check the numeric scorecard", process.stderr)
                self.assertNotIn("Traceback", process.stderr)
                self.assertNotIn(private_marker, process.stdout + process.stderr)
                self.assertFalse((self.work / destination).exists())

    def test_existing_output_is_not_overwritten(self):
        report = self.work / "report.html"
        report.write_text("keep", encoding="utf-8")
        process = self.invoke(EXAMPLE.read_text(encoding="utf-8"))
        self.assertNotEqual(process.returncode, 0)
        self.assertEqual(report.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
