# Layout Systems Plugin (`v1.2.0`)

A cross-harness, **offline-first** design-system layout plugin packaged with **tri-dot manifests** (`.antigravity-plugin/`, `.claude-plugin/`, `.codex-plugin/`), **7 individually callable skills**, **48 structured Tier-1 reference entries**, **46 atomic offline Markdown reference docs** (complete with YAML provenance frontmatter, exact spec tables, model-failure traps, and code snippets), and a **deterministic `/100` layout evaluator CLI**.

## Included Skills

| Skill | Entries | Offline Docs | Core Focus |
|---|---:|---:|---|
| `layout-systems` | Router | 1 | Picks the right system, compares all 5 across 6 dimensions (incl. `rtl`), hosts [authoring guide](skills/layout-systems/references/authoring-offline-reference-plugins.md) |
| `layout-eval` | Evaluator | 1 | Dual-assessment `/100` scoring rubric, static token/grid/a11y/RTL scanner, and multi-variant winner protocol |
| `apple-hig-layout` | 12 | 10 | Visual hierarchy, Liquid Glass, size classes, Dynamic Type, safe areas, macOS, tvOS 2–9 col grids, visionOS FOV/depth/angular scale, watchOS, RTL mirroring |
| `material-3-layout` | 12 | 12 | Scaffold (bars, rails, XR orbiters, 1–3 panes & snap widths), 5 breakpoints, Feed/List-Detail/Supporting/Levitate, 9-slot rulers, opt-in density (`0..-3`), RTL |
| `fluent-2-layout` | 7 | 7 | 17-token 4px ramp (`sizeNone`–`size560`, no `size440`), proximity, 4 grid types, opposite-axis alignment, 6 breakpoints (inclusive CSS), 5 responsive techniques |
| `carbon-layout` | 9 | 9 | `$spacing-01`–`$spacing-13`, `Stack`, designing with space, 8px mini unit, 4/8/16-col 2x Grid, fluid/fixed/hybrid, sizing/ratios, Figma `Auto height`, 7 regions |
| `ant-design-layout` | 8 | 6 | 1440px board, Left-Right / Top-Bottom shells, 24-col raster + 4 handoff rules, two 8-fold arrays (9 verified 1440px sums), `Row`/`Col` API, 7 breakpoints (`xs`–`xxxl`) |

## Three-Tier Offline Reference Architecture

1. **Tier 0 — Master Index (`data/index.json`):** Compact catalog of all 48 entries and 46 offline docs (run `layout_ref.py index` or `layout_ref.py docs` — ~1,500 tokens for the full 5-system entry table; ~250–350 tokens per system).
2. **Tier 1 — Structured Per-Skill Data (`skills/<skill>/data/{tokens,references}.json`):** Normalized JSON with exact values, rules, Do/Don't pairs, and copy-ready code (~150–420 tokens per entry in compact mode).
3. **Tier 2 — Atomic Offline Markdown Docs (`skills/<skill>/references/*.md`):** One concept per file, standardized YAML provenance frontmatter (`spec_version`, `source_url`, `retrieved_at`, `status`), zero URL-only stubs, ≤1,200 tokens target (hard cap 1,400).

## Zero-Dependency CLIs

### Reference Lookup (`scripts/layout_ref.py`)

```bash
python3 scripts/layout_ref.py index                                  # Tier-0 entry table (~1.5k tok)
python3 scripts/layout_ref.py docs --system apple-hig                # Tier-2 offline doc catalog
python3 scripts/layout_ref.py get material-3:scaffold-panes          # Single compact card
python3 scripts/layout_ref.py get ant-design:grid-breakpoints --format code
python3 scripts/layout_ref.py doc material-3/density                 # Full atomic offline Markdown
python3 scripts/layout_ref.py doc cross-system/evaluation-rubric     # /100 scoring rubric doc
python3 scripts/layout_ref.py doc apple-hig/right-to-left --section "Mirroring"
python3 scripts/layout_ref.py tokens carbon --section breakpoints    # Structured token slice
python3 scripts/layout_ref.py search "safe area" --limit 5
python3 scripts/layout_ref.py compare rtl                            # Cross-system table (data/comparisons.json)
python3 scripts/layout_ref.py build-index && python3 scripts/layout_ref.py validate
```

### Layout Evaluator (`scripts/layout_eval.py`)

```bash
python3 scripts/layout_eval.py scan --system material-3 src/         # Deterministic /100 audit
python3 scripts/layout_eval.py scan --system carbon src/ --json      # Structured JSON findings
python3 scripts/layout_eval.py compare-variants --system ant-design v1/ v2/
python3 scripts/layout_eval.py rubric --system apple-hig             # 5x20 rubric & bands
```

*Cross-harness compatibility:* Works identically in Antigravity, Claude Code, and Codex with zero external Python dependencies.
