---
id: material-3:grids-and-rulers
system: material-3
topic: grids-and-rulers
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/grids-spacing/grids
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Grids & Global Rulers

M3 grids scale columns with breakpoints and pair with **global alignment rulers** (`androidx.compose.ui.layout.Ruler`) to maintain focal consistency across screens.

## 1. Three-Step Grid Construction Sequence
1. **Place grid columns** for the active breakpoint (`4` compact → `8` medium/expanded [e.g. `4 + 4` two-pane tablet] → `12` large/extra-large).
2. **Place edge bars & rails** closest to the usable-space perimeter.
3. **Populate interior panes** with a canonical layout.

## 2. Nine-Slot Global Ruler Anatomy
From the official M3 compact & desktop ruler diagram:
1. **Margin** (adjustable wiggle room controlling tightness/looseness)
2. **Bar or safety region** (top edge — protects app bars from status bar)
3. **Title** (anchors app-bar title and icons identically across views)
4. **Content 1** (primary ruler — hero images, headlines, lead components)
5. **Content 2** (secondary ruler — supplementary text or actions)
6. **Content 3** (tertiary nested content alignment)
7. **Content 4** (additional nested alignment track)
8. **Bar or safety region** (bottom edge — protects against gesture nav)
9. **Rail** (leading/trailing rail edge)

## 3. Expressive Margin Ruler Options
- Shift margin rulers narrower or wider to adjust negative space.
- Mix tracks for contrast: e.g., a **full-bleed photo grid** paired with a **wide-margin search bar** on the same screen.

## Example (CSS Named Grid Rulers)
```css
.m3-ruled-page {
  display: grid;
  grid-template-columns:
    [full-start] minmax(16px, 1fr)
    [content-start] minmax(0, 1120px) [content-end]
    minmax(16px, 1fr) [full-end];
}
.m3-ruled-page > .m3-bleed-media { grid-column: full; }
.m3-ruled-page > .m3-title, .m3-ruled-page > .m3-body { grid-column: content; }
```
