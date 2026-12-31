#!/usr/bin/env python3
"""Deterministic, offline layout evaluator CLI for layout-systems.

Stdlib-only. Loads real tokens from skills/<skill>/data/tokens.json and evaluates
CSS, SCSS, HTML, TSX, JSX, Swift, and Kotlin files against the 5-dimension,
100-point Layout Systems Eval Rubric v1.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = PLUGIN_ROOT / "skills"

SYSTEM_TO_SKILL = {
    "apple-hig": "apple-hig-layout",
    "material-3": "material-3-layout",
    "fluent-2": "fluent-2-layout",
    "carbon": "carbon-layout",
    "ant-design": "ant-design-layout",
}

SUPPORTED_EXTENSIONS = {".css", ".scss", ".html", ".tsx", ".jsx", ".swift", ".kt"}

DIMENSIONS = (
    ("token_fidelity", "Token Fidelity"),
    ("grid_and_structure", "Grid & Structure"),
    ("adaptability_and_responsiveness", "Adaptability & Responsiveness"),
    ("accessibility_and_ergonomics", "Accessibility & Ergonomics"),
    ("i18n_and_platform_craft", "i18n & Platform Craft"),
)

SEVERITY_PENALTY = {"P0": 10, "P1": 5, "P2": 2, "P3": 1}
SEVERITY_ORDER = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}

SPACING_PROP_RE = re.compile(
    r"\b(?:padding|margin|gap|row-gap|column-gap)(?:-(?:top|right|bottom|left|inline|block|inline-start|inline-end|block-start|block-end))?\s*:\s*([^;{}]+)",
    re.IGNORECASE,
)
PX_VALUE_RE = re.compile(r"(?<![a-zA-Z0-9_.-])(\d+)\s*px\b", re.IGNORECASE)
MEDIA_QUERY_RE = re.compile(r"@media[^{]+", re.IGNORECASE)
FIXED_WIDTH_RE = re.compile(r"(?<![a-zA-Z-])width\s*:\s*(\d+)\s*px\b", re.IGNORECASE)


def load_system_tokens(system: str) -> dict[str, Any]:
    skill = SYSTEM_TO_SKILL[system]
    path = SKILLS_DIR / skill / "data" / "tokens.json"
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def rating_band(score: int) -> str:
    if score >= 90:
        return "Exemplary"
    if score >= 75:
        return "Solid"
    if score >= 60:
        return "Needs Revision"
    return "Off-Spec"


def line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def make_finding(
    rule_id: str,
    severity: str,
    dimension: str,
    file_path: str,
    line: int,
    message: str,
    remediation_doc: str,
) -> dict[str, Any]:
    return {
        "rule_id": rule_id,
        "severity": severity,
        "dimension": dimension,
        "file": file_path,
        "line": line,
        "message": message,
        "remediation_doc": remediation_doc,
    }


def collect_target_files(paths: list[str]) -> tuple[list[Path], list[str]]:
    files: list[Path] = []
    missing: list[str] = []
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            missing.append(raw)
            continue
        if p.is_file():
            files.append(p)
        else:
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTENSIONS:
                    files.append(child)
    return files, missing


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _css_block_around(text: str, offset: int) -> str:
    start = text.rfind("{", 0, offset)
    end = text.find("}", offset)
    if start == -1 or end == -1:
        line_start = text.rfind("\n", 0, offset) + 1
        line_end = text.find("\n", offset)
        return text[line_start : len(text) if line_end == -1 else line_end]
    return text[start : end + 1]


def check_universal(text: str, fpath: str, ext: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for m in FIXED_WIDTH_RE.finditer(text):
        px = int(m.group(1))
        if px < 1000:
            continue
        block = _css_block_around(text, m.start())
        if re.search(r"\bmax-width\s*:", block, re.IGNORECASE) or "min(" in block.lower():
            continue
        findings.append(
            make_finding(
                "univ:fixed-width-overflow",
                "P1",
                "adaptability_and_responsiveness",
                fpath,
                line_number(text, m.start()),
                f"Fixed width `{px}px` without `max-width` or `min()` risks horizontal overflow on narrow viewports.",
                "cross-system/evaluation-rubric",
            )
        )

    is_multi_col = bool(
        re.search(r"grid-template-columns\s*:\s*(?!none|1fr\b|minmax\([^,]+,\s*1fr\)\s*;)[^;]*\s+[^;]*", text, re.IGNORECASE)
        or len(re.findall(r"<Col\b", text)) >= 2
    )
    has_responsive = bool(
        re.search(
            r"@media|@container|useBreakpoint|sizeClass|horizontalSizeClass|windowSizeClass|"
            r"\b(?:xs|sm|md|lg|xl|xxl|xxxl)\s*=",
            text,
            re.IGNORECASE,
        )
    )
    if is_multi_col and not has_responsive and ext in {".css", ".scss", ".html", ".tsx", ".jsx"}:
        m = re.search(r"grid-template-columns|<Col\b", text, re.IGNORECASE)
        ln = line_number(text, m.start()) if m else 1
        findings.append(
            make_finding(
                "univ:missing-responsive-rules",
                "P2",
                "adaptability_and_responsiveness",
                fpath,
                ln,
                "Multi-column layout has no responsive breakpoints (`@media`, `@container`, `useBreakpoint`, or size-class/span props).",
                "cross-system/evaluation-rubric",
            )
        )
    return findings


def check_apple_hig(text: str, fpath: str, tokens: dict[str, Any]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    lines = text.splitlines()
    tvos_top_min = tokens["safe_areas"]["tvos"]["top_bottom_inset_pt"]
    tvos_side_min = tokens["safe_areas"]["tvos"]["leading_trailing_inset_pt"]
    vision_clear_min = tokens["visionos"]["button_clear_spacing_min_pt"]

    for m in re.finditer(r"UIDevice\.current\.userInterfaceIdiom", text):
        findings.append(
            make_finding(
                "apple-hig:device-idiom-branching",
                "P1",
                "adaptability_and_responsiveness",
                fpath,
                line_number(text, m.start()),
                "Avoid branching layout on `UIDevice.current.userInterfaceIdiom`; adapt using `UserInterfaceSizeClass` instead.",
                "apple-hig/size-classes",
            )
        )

    for idx, line in enumerate(lines, start=1):
        if ".ignoresSafeArea(" in line:
            window = "\n".join(lines[max(0, idx - 3) : min(len(lines), idx + 2)])
            if re.search(r"\b(?:Button|Navigation\w*|TabView)\b", window):
                findings.append(
                    make_finding(
                        "apple-hig:ignores-safe-area-interactive",
                        "P0",
                        "accessibility_and_ergonomics",
                        fpath,
                        idx,
                        "Interactive navigation or button chrome uses `.ignoresSafeArea()`; extend only backgrounds, not controls.",
                        "apple-hig/guides-and-safe-areas",
                    )
                )

    for m in re.finditer(
        r"(?:alignment|textAlignment|edges|padding|frame)\s*[:=(]\s*\.(?:left|right)\b|\.(?:left|right)Anchor\b",
        text,
    ):
        findings.append(
            make_finding(
                "apple-hig:physical-alignment",
                "P2",
                "i18n_and_platform_craft",
                fpath,
                line_number(text, m.start()),
                "Hardcoded `.left`/`.right` breaks automatic RTL mirroring; use `.leading`/`.trailing`.",
                "apple-hig/right-to-left",
            )
        )

    is_tvos = bool(re.search(r"\btvOS\b|\btvos\b|overscan|safeZone|UICollectionViewFlowLayout", text))
    if is_tvos:
        for m in re.finditer(r"\b(?:top|bottom)(?:Inset|Padding|Margin)?\s*[:=]\s*(\d+)\b", text, re.IGNORECASE):
            val = int(m.group(1))
            if 0 < val < tvos_top_min:
                findings.append(
                    make_finding(
                        "apple-hig:tvos-safe-zone",
                        "P1",
                        "i18n_and_platform_craft",
                        fpath,
                        line_number(text, m.start()),
                        f"tvOS top/bottom inset `{val}pt` is below the `{tvos_top_min}pt` overscan safe zone.",
                        "apple-hig/tvos-grids-and-safe-zone",
                    )
                )
        for m in re.finditer(r"\b(?:leading|trailing|left|right)(?:Inset|Padding|Margin)?\s*[:=]\s*(\d+)\b", text, re.IGNORECASE):
            val = int(m.group(1))
            if 0 < val < tvos_side_min:
                findings.append(
                    make_finding(
                        "apple-hig:tvos-safe-zone",
                        "P1",
                        "i18n_and_platform_craft",
                        fpath,
                        line_number(text, m.start()),
                        f"tvOS leading/trailing inset `{val}pt` is below the `{tvos_side_min}pt` overscan safe zone.",
                        "apple-hig/tvos-grids-and-safe-zone",
                    )
                )

    is_visionos = bool(re.search(r"\bvisionOS\b|\bvisionos\b|RealityView|defaultWindowPlacement|\.ornament\(", text))
    if is_visionos:
        for m in re.finditer(r"\bspacing\s*[:=]\s*(\d+)\b", text):
            val = int(m.group(1))
            if 0 < val < vision_clear_min:
                findings.append(
                    make_finding(
                        "apple-hig:visionos-button-spacing",
                        "P1",
                        "accessibility_and_ergonomics",
                        fpath,
                        line_number(text, m.start()),
                        f"visionOS control spacing `{val}pt` is below the `{vision_clear_min}pt` minimum clear gap.",
                        "apple-hig/visionos-spatial-layout",
                    )
                )
    return findings


def check_material_3(text: str, fpath: str, tokens: dict[str, Any]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    min_target = tokens["unit_system"]["touch_target_min_dp"]["width"]
    max_panes = tokens["scaffold_panes"]["max_visible_panes"]
    avoid_overlay = tokens["density"]["avoid_high_density_components"]
    overlay_re = re.compile(r"\b(?:menu|dropdown|snackbar|dialog)\b", re.IGNORECASE)

    lines = text.splitlines()
    for idx, line in enumerate(lines, start=1):
        low = line.lower()
        if "font" in low or "line-height" in low or "border" in low or "radius" in low:
            continue
        is_target_line = bool(re.search(r"min[-_]?(?:height|width)|min(?:Height|Width)|touch|target|button|iconbutton|hit", line, re.IGNORECASE))
        if is_target_line:
            for m in re.finditer(
                r"(?:min[-_]?(?:height|width)|min(?:Height|Width)|height|width|size)\s*[:=(]\s*['\"]?(\d+)\s*(?:px|dp)\b",
                line,
                re.IGNORECASE,
            ):
                val = int(m.group(1))
                if 0 < val < min_target:
                    findings.append(
                        make_finding(
                            "material-3:touch-target-floor",
                            "P1",
                            "accessibility_and_ergonomics",
                            fpath,
                            idx,
                            f"Interactive target dimension `{val}` is below the Material 3 `{min_target}dp/{min_target}px` minimum.",
                            "material-3/density",
                        )
                    )
                    break

    density_match = re.search(
        r"(?:data-density|density|visualDensity)\s*[:=]\s*['\"]?(?:-[123]|compact|high)\b",
        text,
        re.IGNORECASE,
    )
    if density_match and overlay_re.search(text):
        findings.append(
            make_finding(
                "material-3:high-density-overlay",
                "P0",
                "accessibility_and_ergonomics",
                fpath,
                line_number(text, density_match.start()),
                f"Negative/high density should not be applied to {', '.join(avoid_overlay)}.",
                "material-3/density",
            )
        )

    has_rtl = bool(re.search(r'dir\s*=\s*["\']rtl["\']|direction\s*:\s*rtl', text, re.IGNORECASE))
    if has_rtl:
        for m in re.finditer(r"\b(?:margin|padding)-(?:left|right)\s*:|\b(?:margin|padding)(?:Left|Right)\s*:", text):
            findings.append(
                make_finding(
                    "material-3:rtl-physical-spacing",
                    "P1",
                    "i18n_and_platform_craft",
                    fpath,
                    line_number(text, m.start()),
                    "RTL layout uses physical left/right spacing; use logical `inline-start`/`inline-end` (`leading`/`trailing`).",
                    "material-3/bidirectionality-rtl",
                )
            )
        media_m = re.search(r"<(?:video|audio)\b|class\s*=\s*[\"'][^\"']*media[-_]player|<progress\b", text, re.IGNORECASE)
        if media_m and not re.search(r'direction\s*:\s*ltr|dir\s*=\s*["\']ltr["\']', text, re.IGNORECASE):
            findings.append(
                make_finding(
                    "material-3:rtl-media-unpinned",
                    "P1",
                    "i18n_and_platform_craft",
                    fpath,
                    line_number(text, media_m.start()),
                    "Media player or playback progress in an RTL view must stay pinned to `direction: ltr` / `dir=\"ltr\"`.",
                    "material-3/bidirectionality-rtl",
                )
            )

    pane_matches = list(re.finditer(r"(?:data-pane\s*=|<Pane\b|class\s*=\s*[\"'][^\"']*\bpane-\d+\b)", text))
    if len(pane_matches) > max_panes:
        findings.append(
            make_finding(
                "material-3:exceeds-three-panes",
                "P0",
                "grid_and_structure",
                fpath,
                line_number(text, pane_matches[max_panes].start()),
                f"Detected {len(pane_matches)} panes; Material 3 allows at most {max_panes} visible panes simultaneously.",
                "material-3/scaffold-panes",
            )
        )
    return findings


def check_fluent_2(text: str, fpath: str, tokens: dict[str, Any]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    valid_px = {item["value"] for item in tokens["spacing_ramp"]}
    min_web_target = tokens["unit_system"]["touch_target_min"]["ios_web"]["width"]

    for m in re.finditer(r"\b(size440|size140|size180|size600)\b", text):
        findings.append(
            make_finding(
                "fluent-2:invalid-spacing-token",
                "P0",
                "token_fidelity",
                fpath,
                line_number(text, m.start()),
                f"Token `{m.group(1)}` does not exist on the Fluent 2 17-token spacing ramp.",
                "fluent-2/global-spacing-ramp",
            )
        )

    for prop_m in SPACING_PROP_RE.finditer(text):
        for px_m in PX_VALUE_RE.finditer(prop_m.group(1)):
            val = int(px_m.group(1))
            if val <= 64 and val not in valid_px:
                findings.append(
                    make_finding(
                        "fluent-2:off-ramp-spacing",
                        "P2",
                        "token_fidelity",
                        fpath,
                        line_number(text, prop_m.start()),
                        f"Spacing `{val}px` is off the Fluent 2 4px/icon-exception ramp.",
                        "fluent-2/global-spacing-ramp",
                    )
                )

    for idx, line in enumerate(text.splitlines(), start=1):
        low = line.lower()
        if "font" in low or "line-height" in low or "border" in low or "radius" in low:
            continue
        if re.search(r"min[-_]?(?:height|width)|min(?:Height|Width)|button|touch|target", line, re.IGNORECASE):
            for m in re.finditer(r"(?:min[-_]?(?:height|width)|min(?:Height|Width)|height|width)\s*[:=]\s*['\"]?(\d+)\s*px\b", line, re.IGNORECASE):
                val = int(m.group(1))
                if 0 < val < min_web_target:
                    findings.append(
                        make_finding(
                            "fluent-2:touch-target-floor",
                            "P1",
                            "accessibility_and_ergonomics",
                            fpath,
                            idx,
                            f"Control size `{val}px` is below Fluent 2's `{min_web_target}px` minimum web/iOS target.",
                            "fluent-2/global-spacing-ramp",
                        )
                    )
                    break

    max_queries: list[tuple[int, int]] = []
    min_queries: list[tuple[int, int]] = []
    for mq in MEDIA_QUERY_RE.finditer(text):
        q = mq.group(0)
        ln = line_number(text, mq.start())
        if re.search(r"width\s*[<>]\s*\d+\s*px", q):
            findings.append(
                make_finding(
                    "fluent-2:breakpoint-dead-zone",
                    "P1",
                    "adaptability_and_responsiveness",
                    fpath,
                    ln,
                    "Strict `<` or `>` range media query risks 1px dead zones; use inclusive `min-width`/`max-width`.",
                    "fluent-2/breakpoints-and-composition",
                )
            )
            continue
        for mm in re.finditer(r"max-width\s*:\s*(\d+)\s*px", q, re.IGNORECASE):
            max_queries.append((int(mm.group(1)), ln))
        for mm in re.finditer(r"min-width\s*:\s*(\d+)\s*px", q, re.IGNORECASE):
            min_queries.append((int(mm.group(1)), ln))
    for max_px, ln in max_queries:
        for min_px, _ in min_queries:
            if 2 <= (min_px - max_px) <= 4:
                findings.append(
                    make_finding(
                        "fluent-2:breakpoint-dead-zone",
                        "P1",
                        "adaptability_and_responsiveness",
                        fpath,
                        ln,
                        f"Gap between `max-width: {max_px}px` and `min-width: {min_px}px` creates a dead zone.",
                        "fluent-2/breakpoints-and-composition",
                    )
                )
    return findings


def check_carbon(text: str, fpath: str, tokens: dict[str, Any]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    valid_px = {0} | {item["px"] for item in tokens["spacing_scale"]}
    carbon_bps = {bp["px"] for bp in tokens["breakpoints"]}
    wrong_bps = {768, 1024, 1280} - carbon_bps

    for m in re.finditer(r"(?:\$|--cds-)spacing-(?:00|14)\b", text):
        findings.append(
            make_finding(
                "carbon:invalid-spacing-token",
                "P0",
                "token_fidelity",
                fpath,
                line_number(text, m.start()),
                f"Token `{m.group(0)}` does not exist in Carbon; use bare `0` and `$spacing-01`–`$spacing-13`.",
                "carbon/spacing-scale",
            )
        )

    for prop_m in SPACING_PROP_RE.finditer(text):
        for px_m in PX_VALUE_RE.finditer(prop_m.group(1)):
            val = int(px_m.group(1))
            if val <= 160 and val not in valid_px:
                findings.append(
                    make_finding(
                        "carbon:off-scale-spacing",
                        "P2",
                        "token_fidelity",
                        fpath,
                        line_number(text, prop_m.start()),
                        f"Spacing `{val}px` is off the Carbon spacing scale.",
                        "carbon/spacing-scale",
                    )
                )

    for mq in MEDIA_QUERY_RE.finditer(text):
        q = mq.group(0)
        for px_m in PX_VALUE_RE.finditer(q):
            val = int(px_m.group(1))
            if val in wrong_bps:
                findings.append(
                    make_finding(
                        "carbon:wrong-breakpoints",
                        "P1",
                        "adaptability_and_responsiveness",
                        fpath,
                        line_number(text, mq.start()),
                        f"Breakpoint `{val}px` is not a Carbon 2x Grid breakpoint (320, 672, 1056, 1312, 1584px).",
                        "carbon/breakpoints-and-columns",
                    )
                )

    for m in re.finditer(r"repeat\(\s*12\s*,", text):
        findings.append(
            make_finding(
                "carbon:twelve-column-grid",
                "P1",
                "grid_and_structure",
                fpath,
                line_number(text, m.start()),
                "Carbon 2x Grid uses 4/8/16 columns, not a 12-column grid.",
                "carbon/breakpoints-and-columns",
            )
        )

    uses_stack_or_gap = bool(re.search(r"<Stack\b|\bgap\s*:", text))
    if not uses_stack_or_gap:
        for m in re.finditer(r"(?:>\s*\*|\+\s*\*|:not\(:(?:first|last)-child\)|\.item\b|\.card\b)[^{]*\{[^}]*\bmargin-(?:top|bottom)\s*:", text, re.IGNORECASE | re.DOTALL):
            findings.append(
                make_finding(
                    "carbon:child-margin-instead-of-stack",
                    "P2",
                    "grid_and_structure",
                    fpath,
                    line_number(text, m.start()),
                    "Child/sibling vertical margin used without parent `Stack` or `gap`.",
                    "carbon/stack-component",
                )
            )
    return findings


def _find_direct_row_children(row_body: str) -> list[tuple[str, int]]:
    children: list[tuple[str, int]] = []
    depth = 0
    for m in re.finditer(r"<(/?)([A-Za-z][A-Za-z0-9._]*)\b([^>]*)>", row_body):
        closing, tag, attrs = m.group(1), m.group(2), m.group(3)
        self_closing = attrs.rstrip().endswith("/")
        if closing:
            depth = max(0, depth - 1)
            continue
        if depth == 0:
            children.append((tag, m.start()))
        if not self_closing and tag.lower() not in {"br", "hr", "img", "input", "meta", "link"}:
            depth += 1
    return children


def check_ant_design(text: str, fpath: str, tokens: dict[str, Any]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    max_boxes = tokens["raster"]["horizontal_box_count"]["max"]

    for prop_m in SPACING_PROP_RE.finditer(text):
        for px_m in PX_VALUE_RE.finditer(prop_m.group(1)):
            val = int(px_m.group(1))
            if val % 2 == 1:
                findings.append(
                    make_finding(
                        "ant-design:odd-px-value",
                        "P2",
                        "token_fidelity",
                        fpath,
                        line_number(text, prop_m.start()),
                        f"Odd pixel value `{val}px` violates Ant Design's even-number / 8-fold spacing rule.",
                        "ant-design/24-column-raster-and-handoff",
                    )
                )
    for gm in re.finditer(r"\bgutter\s*=\s*\{?\s*(\d+)\s*\}?", text):
        val = int(gm.group(1))
        if val % 2 == 1:
            findings.append(
                make_finding(
                    "ant-design:odd-px-value",
                    "P2",
                    "token_fidelity",
                    fpath,
                    line_number(text, gm.start()),
                    f"Odd gutter value `{val}` violates Ant Design's `(16 + 8n)px` even-number rule.",
                    "ant-design/grid-row-col-api",
                )
            )

    for row_m in re.finditer(r"<Row\b[^>]*>(.*?)</Row>", text, re.DOTALL):
        body = row_m.group(1)
        body_start = row_m.start(1)
        children = _find_direct_row_children(body)
        col_count = 0
        for tag, rel_off in children:
            if tag != "Col":
                findings.append(
                    make_finding(
                        "ant-design:row-non-col-child",
                        "P0",
                        "grid_and_structure",
                        fpath,
                        line_number(text, body_start + rel_off),
                        f"Direct child `<{tag}>` inside `<Row>` breaks Ant Design's `Row > Col > content` nesting rule.",
                        "ant-design/grid-row-col-api",
                    )
                )
            else:
                col_count += 1
        if col_count > max_boxes:
            findings.append(
                make_finding(
                    "ant-design:too-many-cols-in-row",
                    "P2",
                    "grid_and_structure",
                    fpath,
                    line_number(text, row_m.start()),
                    f"`<Row>` has {col_count} direct `<Col>` children; Ant Design recommends 1–{max_boxes} horizontal boxes per row.",
                    "ant-design/24-column-raster-and-handoff",
                )
            )

    for sm in re.finditer(r"<Sider\b[^>]*width\s*=\s*(?:\{?\s*['\"]\d+%['\"]\s*\}?|\{\{\s*[^}]*%\s*\}\})[^>]*>", text):
        findings.append(
            make_finding(
                "ant-design:percent-width-sider",
                "P1",
                "adaptability_and_responsiveness",
                fpath,
                line_number(text, sm.start()),
                "`<Sider>` uses a percentage width; Left-Right shells fix the sidebar width (e.g., 208px, 272px, 64px).",
                "ant-design/adaptation-archetypes",
            )
        )

    has_grid_or_truncate = bool(
        re.search(r"display\s*:\s*grid|grid-template-columns", text, re.IGNORECASE)
        and re.search(r"\b\d+fr\b|white-space\s*:\s*nowrap|overflow\s*:\s*hidden", text, re.IGNORECASE)
    )
    has_min_zero = bool(re.search(r"min-width\s*:\s*0|minWidth\s*:\s*0|minmax\(\s*0\s*,", text))
    if has_grid_or_truncate and not has_min_zero:
        m = re.search(r"display\s*:\s*grid|grid-template-columns", text, re.IGNORECASE)
        findings.append(
            make_finding(
                "ant-design:missing-grid-min-width-zero",
                "P2",
                "grid_and_structure",
                fpath,
                line_number(text, m.start()) if m else 1,
                "Grid container with fractional tracks or nowrap/overflow content lacks `min-width: 0` or `minmax(0, ...)`.",
                "ant-design/grid-row-col-api",
            )
        )
    return findings


SYSTEM_CHECKERS = {
    "apple-hig": check_apple_hig,
    "material-3": check_material_3,
    "fluent-2": check_fluent_2,
    "carbon": check_carbon,
    "ant-design": check_ant_design,
}


def evaluate_paths(system: str, paths: list[str]) -> tuple[dict[str, Any] | None, list[str]]:
    files, missing = collect_target_files(paths)
    if missing:
        return None, missing

    tokens = load_system_tokens(system)
    checker = SYSTEM_CHECKERS[system]
    findings: list[dict[str, Any]] = []

    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        disp = _display_path(f)
        findings.extend(check_universal(text, disp, f.suffix.lower()))
        findings.extend(checker(text, disp, tokens))

    findings.sort(key=lambda x: (SEVERITY_ORDER[x["severity"]], x["file"], x["line"], x["rule_id"]))

    dimensions: dict[str, int] = {key: 20 for key, _ in DIMENSIONS}
    counts: dict[str, int] = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    for fnd in findings:
        sev = fnd["severity"]
        counts[sev] += 1
        dim = fnd["dimension"]
        dimensions[dim] = max(0, dimensions[dim] - SEVERITY_PENALTY[sev])

    total = sum(dimensions.values())
    return {
        "schema_version": "layout-eval/v1",
        "system": system,
        "files_scanned": len(files),
        "total_score": total,
        "band": rating_band(total),
        "dimensions": dimensions,
        "severity_counts": counts,
        "findings": findings,
    }, []


def print_scan_report(report: dict[str, Any]) -> None:
    print(f"## Layout Eval — `{report['system']}` ({report['total_score']}/100, {report['band']})")
    print(f"Files scanned: {report['files_scanned']} | Findings: P0={report['severity_counts']['P0']}, P1={report['severity_counts']['P1']}, P2={report['severity_counts']['P2']}, P3={report['severity_counts']['P3']}")
    print("\n| Dimension | Score |")
    print("|---|---:|")
    for key, label in DIMENSIONS:
        print(f"| {label} | {report['dimensions'][key]}/20 |")
    if report["findings"]:
        print("\n### Findings")
        for fnd in report["findings"]:
            print(
                f"- **[{fnd['severity']}]** `{fnd['rule_id']}` at `{fnd['file']}:{fnd['line']}` "
                f"— {fnd['message']} (ref: `{fnd['remediation_doc']}`)"
            )
    else:
        print("\nNo deterministic layout violations found.")


def cmd_scan(args: argparse.Namespace) -> int:
    report, missing = evaluate_paths(args.system, args.paths)
    if missing:
        sys.stderr.write(f"ERROR: path(s) not found: {', '.join(missing)}\n")
        return 1
    assert report is not None
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_scan_report(report)
    return 0


def cmd_compare_variants(args: argparse.Namespace) -> int:
    if len(args.paths) < 2:
        sys.stderr.write("ERROR: compare-variants requires at least 2 variant paths.\n")
        return 1
    variants: list[dict[str, Any]] = []
    for raw in args.paths:
        report, missing = evaluate_paths(args.system, [raw])
        if missing:
            sys.stderr.write(f"ERROR: variant path not found: {raw}\n")
            return 1
        assert report is not None
        variants.append({"variant": raw, **report})

    variants.sort(
        key=lambda v: (
            -v["total_score"],
            v["severity_counts"]["P0"],
            v["severity_counts"]["P1"],
            len(v["findings"]),
            v["variant"],
        )
    )
    payload = {
        "schema_version": "layout-eval-compare/v1",
        "system": args.system,
        "winner": variants[0]["variant"],
        "winner_eligible": variants[0]["severity_counts"]["P0"] == 0,
        "rankings": variants,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"## Variant Comparison — `{args.system}`")
        print(f"Top-ranked: `{payload['winner']}` (eligible={payload['winner_eligible']})\n")
        print("| Rank | Variant | Score | Band | P0 | P1 | P2 | P3 |")
        print("|---:|---|---:|---|---:|---:|---:|---:|")
        for idx, v in enumerate(variants, start=1):
            c = v["severity_counts"]
            print(f"| {idx} | `{v['variant']}` | {v['total_score']}/100 | {v['band']} | {c['P0']} | {c['P1']} | {c['P2']} | {c['P3']} |")
    return 0


def cmd_rubric(args: argparse.Namespace) -> int:
    payload: dict[str, Any] = {
        "schema_version": "layout-eval-rubric/v1",
        "system": args.system or "cross-system",
        "max_total": 100,
        "dimensions": [{"key": k, "label": lbl, "max_points": 20} for k, lbl in DIMENSIONS],
        "severity_penalties": SEVERITY_PENALTY,
        "bands": [
            {"min": 90, "max": 100, "label": "Exemplary"},
            {"min": 75, "max": 89, "label": "Solid"},
            {"min": 60, "max": 74, "label": "Needs Revision"},
            {"min": 0, "max": 59, "label": "Off-Spec"},
        ],
    }
    if args.system:
        tokens = load_system_tokens(args.system)
        payload["spec_version"] = tokens.get("spec_version", "")
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        title = f"Layout Systems Eval Rubric v1 ({args.system})" if args.system else "Layout Systems Eval Rubric v1"
        print(f"## {title}")
        print("| Dimension | Key | Max Pts |")
        print("|---|---|---:|")
        for k, lbl in DIMENSIONS:
            print(f"| {lbl} | `{k}` | 20 |")
        print("\nPenalties: " + ", ".join(f"{k}=-{v}" for k, v in SEVERITY_PENALTY.items()))
        print("Bands: 90-100 Exemplary | 75-89 Solid | 60-74 Needs Revision | <60 Off-Spec")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Deterministic offline layout evaluator for layout-systems.")
    sub = p.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan files or directories against one design system.")
    p_scan.add_argument("--system", required=True, choices=sorted(SYSTEM_TO_SKILL.keys()))
    p_scan.add_argument("paths", nargs="+", help="Files or directories to evaluate")
    p_scan.add_argument("--json", action="store_true")
    p_scan.set_defaults(func=cmd_scan)

    p_cmp = sub.add_parser("compare-variants", help="Rank two or more candidate layouts against one system.")
    p_cmp.add_argument("--system", required=True, choices=sorted(SYSTEM_TO_SKILL.keys()))
    p_cmp.add_argument("paths", nargs="+", help="Candidate files or directories")
    p_cmp.add_argument("--json", action="store_true")
    p_cmp.set_defaults(func=cmd_compare_variants)

    p_rub = sub.add_parser("rubric", help="Print the 5-dimension, 100-point rubric.")
    p_rub.add_argument("--system", choices=sorted(SYSTEM_TO_SKILL.keys()))
    p_rub.add_argument("--json", action="store_true")
    p_rub.set_defaults(func=cmd_rubric)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
