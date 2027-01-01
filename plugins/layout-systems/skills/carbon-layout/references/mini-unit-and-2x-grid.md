---
id: carbon:2x-grid-mini-unit
system: carbon
topic: mini-unit-and-2x-grid
spec_version: "IBM Carbon 2x Grid Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/overview#mini-unit
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — Mini Unit & 2x Grid Fundamentals

## 1. The 8×8 px Mini Unit
- Basic geometric atom of the Carbon 2x Grid (`1 m.u. = 8 px`).
- **Fluid grids divide by 2**; **fixed grids multiply by 2**. At breakpoint boundaries, fluid columns and fixed sizing scales match exactly.
- Margins and padding are always applied in **fixed mini-unit multiples**.
- **Dense-content decision tree:** *"For dense content, use mini units for further alignment and spatial guidance."*

## 2. Margins, Padding & Gutters
- **Margins:** Fixed size within each breakpoint (`0 px` Small, `16 px` Medium/Large/X-Large, `24 px` Max), even when columns are fluid.
- **Padding:** Fixed **`16 px`** across all standard breakpoints.
  - **Always align type against the padding edge — never *on* the padding.**
  - **Design-tool caveat:** Some design tools add default padding to text boxes — **check and remove default text-box padding** before aligning type flush to the `16 px` box edge.
- **Gutters:** Each grid box margin matches its `16 px` padding → **`16 + 16 = 32 px` total gutter**.
  - **Present (`32 px`):** Use when content warrants clearer separation.
  - **Gutterless (`0 px`):** Use for closely related content/tiles.

## 3. Key Lines
- Ensure the overall layout establishes visible **horizontal and vertical key lines** along which multiple objects align equally.

## Example (CSS)
```css
.cds-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  column-gap: 32px; /* or 0 for gutterless */
  padding-inline: 0;
}
@media (min-width: 672px)  { .cds-grid { grid-template-columns: repeat(8, minmax(0, 1fr)); padding-inline: 16px; } }
@media (min-width: 1056px) { .cds-grid { grid-template-columns: repeat(16, minmax(0, 1fr)); } }
@media (min-width: 1584px) { .cds-grid { padding-inline: 24px; } }
.cds-grid__tile { padding: 16px; }
```
