---
name: carbon-layout
description: Apply IBM Carbon Design System spacing and 2x Grid layout foundations. Covers $spacing-01–$spacing-13 (no $spacing-00), parent-owned Stack, designing with space, 8px mini unit, 4/8/16-col breakpoints, fluid/fixed/hybrid behaviors, sizing scale & aspect ratios, Figma Auto-height text-box rules, and 7 screen regions / panel behaviors.
---

# IBM Carbon Spacing & 2x Grid Layout

Build disciplined enterprise interfaces anchored on IBM Carbon's **8px square mini unit**, **13-step spacing scale (`$spacing-01`–`$spacing-13`)**, parent-owned **`Stack`**, and **4 / 8 / 16-column 2x Grid**.

## Spatial Thesis

Before changing layout code, state:
1. **Spacing hierarchy:** Which `$spacing-01`–`$spacing-13` tokens separate internals vs. peers vs. headings — and which step down explicitly at breakpoints.
2. **Parent-owned stacking:** Delegate sibling rhythm to `Stack` (`gap`) rather than child outer margins.
3. **2x Grid scaling mode:** **Fluid** (more detail per item), **Fixed** (more visible items), or **Hybrid** (Headers, Side Panels, Content, Data Tables — no aspect ratios).
4. **Key lines & panel influence:** Declare **Flexible** (hover-expand), **Fixed**, or **Floating** panels across Carbon's 7 screen regions.

## Token-Efficient Lookup

Resolve `<plugin-root>` as `../..` from this skill folder:

```bash
python3 "<plugin-root>/scripts/layout_ref.py" index --system carbon
python3 "<plugin-root>/scripts/layout_ref.py" get carbon:grid-behaviors
python3 "<plugin-root>/scripts/layout_ref.py" doc carbon/vertical-rhythm-and-components
python3 "<plugin-root>/scripts/layout_ref.py" tokens carbon --section breakpoints
```

*Shell unavailable fallback:* Read `data/tokens.json` or the routed `references/<topic>.md` file directly from this skill directory.

## Component Routing Table (9 Atomic Offline Docs)

| Component / Topic | Entry ID | Offline Reference |
|---|---|---|
| `$spacing-01`–`$spacing-13`, Sass syntax, `center`/`auto`/`gutter`, FAQ | `carbon:spacing-scale` | [references/spacing-scale.md](references/spacing-scale.md) |
| Parent-owned `Stack` component & custom `gap` | `carbon:stacking` | [references/stack-component.md](references/stack-component.md) |
| Designing with space: relationships, hierarchy & white space | `carbon:designing-with-space` | [references/designing-with-space.md](references/designing-with-space.md) |
| 8px mini unit, 16px padding, 32px gutter & key lines | `carbon:2x-grid-mini-unit` | [references/mini-unit-and-2x-grid.md](references/mini-unit-and-2x-grid.md) |
| 5 breakpoints (`320`–`1584px`), boundary math & 4/8/16 cols | `carbon:breakpoints-16-col` | [references/breakpoints-and-columns.md](references/breakpoints-and-columns.md) |
| Fluid vs. fixed vs. hybrid behaviors & Data Table matrix | `carbon:grid-behaviors` | [references/grid-behaviors-fluid-fixed-hybrid.md](references/grid-behaviors-fluid-fixed-hybrid.md) |
| Fixed sizing scale (`8`–`80px`), 6 aspect ratios & `2:1` math | `carbon:sizing-scale-ratios` | [references/sizing-scale-and-aspect-ratios.md](references/sizing-scale-and-aspect-ratios.md) |
| Vertical rhythm, Figma `Auto height` & minor component scale | `carbon:vertical-rhythm-components` | [references/vertical-rhythm-and-components.md](references/vertical-rhythm-and-components.md) |
| 7 screen regions & Flexible / Fixed / Floating panels | `carbon:screen-regions-panels` | [references/screen-regions-and-panels.md](references/screen-regions-and-panels.md) |

## Core Guardrails (Carbon Floor)

- **Exact scale & syntax:** Use `$spacing-01`–`$spacing-13` (bare `0` — no `$spacing-00`), and step static tokens explicitly at breakpoints; using the 2x Grid for horizontal spacing is encouraged.
- **No scale cross-contamination:** `$spacing-04` (`12px`) and `$spacing-08` (`40px`) are NOT in the 2x Grid fixed base scale (`8,16,24,32,48,64,80px`).
- **Fluid between breakpoints, mini-unit locked at breakpoints:** Let fluid columns scale by percentage at intermediate widths; never swap Carbon breakpoints for Bootstrap/Tailwind.
- **Design-tool text-box hygiene:** Strip default text-box padding, use Figma `Auto height`, and snap vertical spacers to the text box (not rigidly to the 8px mini unit).
- **Panel discipline:** Flexible panels have non-adjustable expanded width and expand on hover over any portion; Floating panels (plus inline menus, dropdowns, tooltips) must be dismissible.

## Verification Checklist

- [ ] Margins/padding/gaps map to `$spacing-01`–`$spacing-13`, `0`, `center`, `auto`, `gutter`, or percentages (`50%`, `33%`).
- [ ] Reusable child components stay margin-free inside parent `Stack` containers.
- [ ] Breakpoints match `320` (4 col, 0 margin), `672` (8 col), `1056` (16 col, 64px), `1312` (16 col), `1584` (16 col, 24px margin).
- [ ] Text aligns against (not on) `16px` padding; Figma specs use `Auto height` with spacers snapped to text boxes.
- [ ] Side panels declare Flexible, Fixed, or Floating behavior at full browser height.
