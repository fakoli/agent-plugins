---
name: layout-systems
description: Choose, compare, and query offline layout specifications and atomic Markdown references across Apple HIG, Material Design 3, Microsoft Fluent 2, IBM Carbon, and Ant Design in a token-efficient way. Also documents how to author and maintain offline-first, multi-skill reference plugins.
---

# Layout Systems Router

Route layout tasks to the right design-system skill and pull only the exact offline entries, token slices, or atomic Markdown docs needed — never dump all five design systems into context or hit the web when local references cover the spec.

## Pick the Right Individual Skill

Each system lives in its own standalone skill folder:

| Target Platform / Product Archetype | Skill to Load | Signature Layout Grammar |
|---|---|---|
| Apple native (iOS, iPadOS, macOS, tvOS, visionOS, watchOS) | `apple-hig-layout` | Size classes, Liquid Glass, safe areas, tvOS 2–9 col grids, visionOS FOV/depth/angular scale, RTL matrix |
| Android, Compose, Flutter, or adaptive multi-pane apps | `material-3-layout` | Scaffold (bars/rails/XR orbiters/1–3 panes), 5 breakpoints, canonical layouts, 9-slot rulers, opt-in density, RTL |
| Windows, Microsoft 365, cross-platform Web React | `fluent-2-layout` | 17-token 4px ramp (no `size440`), 4 grid types, opposite-axis alignment, 6 breakpoints, 5 responsive techniques |
| Data-dense enterprise web apps, IBM / Carbon UIs | `carbon-layout` | `$spacing-01`–`$spacing-13`, parent `Stack`, 8px mini unit, 4/8/16-col 2x Grid, Figma `Auto height`, 7 regions |
| Enterprise admin consoles & B2B dashboards | `ant-design-layout` | 1440px board, Left-Right / Top-Bottom shells, 24-col Flex `Row`/`Col`, 7 breakpoints (`xs`–`xxxl`), two 8-fold arrays |
| Auditing, scoring, or comparing layout variants | `layout-eval` | 5×20 `/100` rubric, dual holistic + deterministic scan (`layout_eval.py`), variant ranking |

## Three-Tier Offline Lookup Workflow

Resolve `<plugin-root>` as `../..` from this skill folder:

1. **Tier 0 — Scan the compact catalog (entries or offline docs):**
   ```bash
   python3 "<plugin-root>/scripts/layout_ref.py" index
   python3 "<plugin-root>/scripts/layout_ref.py" docs --system material-3
   python3 "<plugin-root>/scripts/layout_ref.py" search "<topic>" --limit 5
   ```
2. **Tier 1 — Fetch one structured card or token slice (~150–400 tokens):**
   ```bash
   python3 "<plugin-root>/scripts/layout_ref.py" get <system>:<slug>
   python3 "<plugin-root>/scripts/layout_ref.py" get <system>:<slug> --format code
   python3 "<plugin-root>/scripts/layout_ref.py" tokens <system> --section <section>
   ```
3. **Tier 2 — Read one atomic offline Markdown reference (≤1,200 tokens; optional `--section`):**
   ```bash
   python3 "<plugin-root>/scripts/layout_ref.py" doc material-3/density
   python3 "<plugin-root>/scripts/layout_ref.py" doc apple-hig:visionos-spatial-fov-depth-scale --section "Angular Points"
   python3 "<plugin-root>/scripts/layout_ref.py" doc cross-system/authoring-offline-reference-plugins
   python3 "<plugin-root>/scripts/layout_ref.py" doc cross-system/evaluation-rubric
   ```

## Evaluate & Compare Layouts

Score any layout implementation or rank competing variants deterministically with `scripts/layout_eval.py` (see the `layout-eval` skill for the full dual-assessment workflow):

```bash
python3 "<plugin-root>/scripts/layout_eval.py" scan --system material-3 src/
python3 "<plugin-root>/scripts/layout_eval.py" compare-variants --system carbon variant-a/ variant-b/
python3 "<plugin-root>/scripts/layout_eval.py" rubric --system apple-hig
```

*Shell unavailable fallback:* Read `data/comparisons.json` or the routed `skills/<skill>/references/<topic>.md` file directly via `read_file`.

## Cross-System Comparison Commands

Backed by `data/comparisons.json`:

```bash
python3 "<plugin-root>/scripts/layout_ref.py" compare spacing
python3 "<plugin-root>/scripts/layout_ref.py" compare breakpoints
python3 "<plugin-root>/scripts/layout_ref.py" compare grid
python3 "<plugin-root>/scripts/layout_ref.py" compare touch-targets
python3 "<plugin-root>/scripts/layout_ref.py" compare adaptation
python3 "<plugin-root>/scripts/layout_ref.py" compare rtl
```

## Plugin Authoring & Maintenance Guide

To add a 6th design system or refresh specs cleanly across Antigravity, Claude Code, and Codex, read [references/authoring-offline-reference-plugins.md](references/authoring-offline-reference-plugins.md).

## Universal Layout Craft Floor

- **Hierarchy from priority, not box borders:** Use proximity and negative space before reaching for dividers or nested cards.
- **Explicit scale commitment:** Never mix tokens across systems accidentally (e.g., Carbon 16-col with Ant Design 24-col spans) without declaring a hybrid spec.
- **Real content & extremes:** Verify narrowest/widest breakpoints, enlarged text, long strings/RTL, and empty states.
- **Accessible targets & DOM order:** Keep focus order aligned with visual order and honor target floors (`44×44` iOS/Web, `48×48` Android/M3, `≥60 pt` centers + `≥16 pt` clear gap on visionOS).
