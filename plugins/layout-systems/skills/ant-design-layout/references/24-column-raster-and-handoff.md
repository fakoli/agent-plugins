---
ids:
  - ant-design:grid-unit-24-raster
  - ant-design:handoff-rules
system: ant-design
topic: 24-column-raster-and-handoff
spec_version: "Ant Design Layout Spec & Grid Docs"
source_url: https://ant.design/docs/spec/layout
retrieved_at: 2026-12-31
status: active
---

# Ant Design — 8px Grid Unit, 24-Column Raster & Handoff Contract

## 1. 8px Grid Unit & 24-Column Raster
- **Base grid unit:** **`8 px`** — even, cleanly divisible, and aligned with mainstream displays.
- **24-column raster:** Example `1168 px` content area on a `1440 px` top-bottom board divided into `24` columns (divisible by `2, 3, 4, 6, 8, 12` — playground equal divisions: `2, 3, 4, 6, 8, 12` cols).
- **Fixed Gutter, Elastic Columns:** As the viewport resizes inside a range, column widths scale proportionally while **Gutter width remains fixed**.
- **Box concept & density:** Divided areas are called **"boxes"**. Recommend **`1–4` boxes horizontally** (at least 1, at most 4), proportional to the screen, with typography tuned to the box unit. *Layout uses the 24-grid to define box widths without rigidly adhering to it everywhere.*

## 2. Four Designer–Engineer Handoff Rules
Bridge fixed graphic-design grids and elastic front-end grids by stating all four facts explicitly:
1. **Clear definition of dynamic layout area** (which regions stay fixed vs. flex).
2. **Always use even numbers** (prevent sub-pixel rounding drift).
3. **Deliver critical numbers explicitly** (**Gutter** width and **Column** count).
4. **Always use beginning column and ending column to define blocks** (never raw pixel widths inside a fluid region).

## Example (Explicit 24-Column CSS Grid Lines)
```css
.ant-raster-24 {
  display: grid;
  grid-template-columns: repeat(24, minmax(0, 1fr));
  gap: 16px 24px; /* even, fixed gutters */
}
.ant-block-nav   { grid-column: 1 / 6; }   /* cols 1..5 */
.ant-block-main  { grid-column: 6 / 19; }  /* cols 6..18 */
.ant-block-aside { grid-column: 19 / 25; } /* cols 19..24 */
```
