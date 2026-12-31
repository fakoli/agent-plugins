---
id: fluent-2:grid-anatomy
system: fluent-2
topic: grid-anatomy
spec_version: "Fluent 2 Layout"
source_url: https://fluent2.microsoft.design/layout
retrieved_at: 2026-12-31
status: active
---

# Microsoft Fluent 2 — Grid Anatomy

There is no one-size-fits-all grid behavior. Select **fixed**, **stretch**, or **hybrid** grid models based on the content type.

## 1. Three Foundational Elements
Fluent 2 states that all grids are built from **three elements**:
1. **Columns:** Building blocks marking where elements are placed. A **12-column** framework is standard for flexibility, easy division, composability, and responsive updating.
2. **Gutters:** Negative space between columns; width **must be a multiple of the 4px base unit** and may change across breakpoints.
3. **Margins:** Space outside the **grid columns and rows** (not just left/right sides); may be **fixed or percentage-based** and may change across breakpoints.

## 2. Compositional Concept: Regions
- **Regions** are groupings of columns, rows, or modules that form an element of a composition.
- **Priority rule:** The **most important elements and content occupy the largest pieces of the grid**.

## Model-Failure Traps
- Conflating *regions* as a 4th primitive grid track instead of a grouping of columns/rows/modules.
- Assigning arbitrary non-4px-multiple gutter widths or equal-sized regions to unequal-priority content.

## Example (Illustrative 12-Column CSS Grid)
```css
/* Spans and margins below are illustrative — Fluent 2 defines relationships, not fixed px constants */
.f2-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  column-gap: var(--f2-size-160);
  padding-inline: var(--f2-size-160);
}
@media (min-width: 1024px) {
  .f2-grid { column-gap: var(--f2-size-240); padding-inline: var(--f2-size-320); }
}
.f2-region-primary { grid-column: span 8; }
.f2-region-side { grid-column: span 4; }
```
