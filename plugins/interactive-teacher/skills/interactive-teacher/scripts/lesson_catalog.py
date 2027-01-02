#!/usr/bin/env python3
"""Token-efficient progressive-disclosure inspector for the interactive-teacher skill."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
REFS_DIR = SKILL_DIR / "references"
EXAMPLES_DIR = SKILL_DIR / "examples"

STYLES = {
    "workstation-lab": {
        "best_for": "Hardware, GPUs, ML quantization, infra, memory/bandwidth math.",
        "widgets": "slider-budget-sim, before-after-lab, file-code-explorer",
        "layout": "Constraint pills, stacked capacity bar simulator, tabular stat row, 2-col formula/anatomy.",
    },
    "editorial-explainer": {
        "best_for": "Strategy, product, research, finance, history, conceptual storytelling.",
        "widgets": "stage-stepper, before-after-lab, decision-weights-and-jargon",
        "layout": "Generous whitespace, 65ch prose measure, myth-vs-reality contrast cards, calm progression.",
    },
    "diagram-studio": {
        "best_for": "Architecture, networking, protocols, pipelines, multi-stage flows.",
        "widgets": "flow-mode-toggle, stage-stepper, file-code-explorer",
        "layout": "Inline SVG/node flow canvas (min 12px text) + clickable input/transform/output inspector.",
    },
    "code-anatomy": {
        "best_for": "Codebase onboarding, SDK/API walkthroughs, algorithms, debugging.",
        "widgets": "file-code-explorer, flow-mode-toggle, stage-stepper",
        "layout": "Split file tree (Edit vs Leave Alone), multi-line code inspector, Symptom->Cause->Fix.",
    },
    "decision-matrix": {
        "best_for": "Model/tool comparisons, architecture trade-offs, buy-vs-build choices.",
        "widgets": "decision-weights-and-jargon, slider-budget-sim, stage-stepper",
        "layout": "Live weighted priority sliders, scenario presets, re-ranked score bars, risk table.",
    },
}

WIDGETS = {
    "slider-budget-sim": "Capacity/budget simulator with presets, range slider, bar, and verdict.",
    "before-after-lab": "Toggle comparing naive/broken approach vs transformed/fixed result.",
    "stage-stepper": "Sequential lifecycle stepper with Prev/Next, analogy, and runtime note.",
    "flow-mode-toggle": "Node flow diagram switching between 2-3 modes (no ASCII art).",
    "file-code-explorer": "Split-pane file tree separating EDIT vs KEEP files with code viewer.",
    "decision-weights-and-jargon": "Weighted trade-off ranker with live priority sliders and bars.",
}


def extract_widget(widget_id: str) -> str:
    text = (REFS_DIR / "widget-patterns.md").read_text(encoding="utf-8")
    pattern = rf"<!-- WIDGET: {re.escape(widget_id)} -->(.*?)<!-- END_WIDGET -->"
    m = re.search(pattern, text, flags=re.S)
    if not m:
        raise SystemExit(f"Unknown widget id: {widget_id}")
    return m.group(1).strip()


def extract_style(style_id: str) -> str:
    if style_id not in STYLES:
        raise SystemExit(f"Unknown style id: {style_id}")
    text = (REFS_DIR / "taste-and-styles.md").read_text(encoding="utf-8")
    pattern = rf"(### `{re.escape(style_id)}`.*?)(?=\n### `|\Z)"
    m = re.search(pattern, text, flags=re.S)
    info = STYLES[style_id]
    lines = [
        f"Style: {style_id}",
        f"Best for: {info['best_for']}",
        f"Recommended widgets: {info['widgets']}",
        f"Layout grammar: {info['layout']}",
        "",
        "Core taste rules: 1px hairline borders (12px radius), single active accent,",
        "semantic colors paired with text/SVG (no emoji UI icons), tabular-nums mono",
        "only for code/IDs/metrics, max 2-col dense text, zero ASCII box-frame art.",
    ]
    if m:
        lines.extend(["", m.group(1).strip()])
    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser(description="Inspect interactive-teacher styles, widgets, and schemas.")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--list-styles", action="store_true", help="List all 5 visual design styles.")
    g.add_argument("--list-widgets", action="store_true", help="List all 6 reusable interactive widgets.")
    g.add_argument("--show-style", metavar="ID", help="Show focused rules for one visual design style.")
    g.add_argument("--show-widget", metavar="ID", help="Print copy-paste snippet for one widget.")
    g.add_argument("--show-schema", action="store_true", help="Print minimal lessons.json example.")
    args = p.parse_args()

    if args.list_styles:
        print("ID                  | Best For")
        print("---                 | ---")
        for k, v in STYLES.items():
            print(f"{k:<19} | {v['best_for']}")
    elif args.list_widgets:
        print("ID                          | Purpose")
        print("---                         | ---")
        for k, v in WIDGETS.items():
            print(f"{k:<27} | {v}")
    elif args.show_style:
        print(extract_style(args.show_style))
    elif args.show_widget:
        print(extract_widget(args.show_widget))
    elif args.show_schema:
        print((EXAMPLES_DIR / "lessons-minimal.json").read_text(encoding="utf-8").rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
