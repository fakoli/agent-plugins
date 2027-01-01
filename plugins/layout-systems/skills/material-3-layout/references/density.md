---
id: material-3:density
system: material-3
topic: density
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/grids-spacing/density
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Information Density, Component Scaling & `dp`

## 1. Information Density vs. Component Scaling
- **Information density:** Adjusts how much content fits on screen via **margins, spacers, and padding** *without* shrinking components (tables, lists, long forms, news, finance dashboards).
- **Component scaling:** Adjusts internal spacing inside individual components.
- **Critical invariant:** **NEVER change density automatically** when breakpoints or orientation change — only when the user explicitly opts in.

## 2. Component Density Scale (`0`, `-1`, `-2`, `-3`)
- `0` = default density; `-1`, `-2`, `-3` progressively tighten space.
- Each negative step typically **reduces top/bottom padding or component height by `4 dp`**.
- **Center grouped elements** inside their parent container (official text field spec example: **`20 dp`** label-to-input gap, centered).
- **Text size MUST NOT change** when the container scales.

## 3. Forbidden High-Density UIs & Accessibility Floor
- **DO NOT** increase density on **focused-task UIs** like dropdown menu selection (violation example: `38 dp` item height).
- **DO NOT** increase density on **alert/change components**: **snackbars** or **dialogs**.
- **Opt-in below `48×48 dp` (`48×48 CSS px`):** Never drop targets below `48×48` by default.
- **Revertibility rule:** Density/settings controls themselves must stay at **`48×48 CSS px`** so users can always revert easily.
- **Decouple visual vs. hit target:** Keep `48×48 dp` hit area even when visuals are smaller — e.g., **`24×24 dp` icon** or **`36 dp`-tall button** inside a **`48 dp`** hit target (caution example: `40 dp` selectable target).

## 4. Pixel Density & `dp` Formulas
- `pixel_density = screen_px / screen_inches`
- `1 dp = 1 physical px` at **`160` screen density**
- `dp = (width_px * 160) / screen_density`

| Physical Width | Screen Density | Pixels | Equivalent `dp` |
|---:|---:|---:|---:|
| `1.5 in` | `120` | `180 px` | `240 dp` |
| `1.5 in` | `160` | `240 px` | `240 dp` |
| `1.5 in` | `240` | `360 px` | `240 dp` |

## Example (CSS Opt-In Density Preserving Hit Target & Text Size)
```css
.m3-item {
  --md-density-step: 0; /* user opt-in: 0, -1, -2, -3 */
  display: flex;
  align-items: center;
  min-height: 48px; /* preserve accessible hit target */
  font-size: 1rem;  /* text size never shrinks with density */
}
.m3-item__visual {
  height: calc(48px + var(--md-density-step) * 4px); /* 48, 44, 40, 36px */
}
```
