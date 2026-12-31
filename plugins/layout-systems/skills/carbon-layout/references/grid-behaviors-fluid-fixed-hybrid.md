---
id: carbon:grid-behaviors
system: carbon
topic: grid-behaviors-fluid-fixed-hybrid
spec_version: "IBM Carbon 2x Grid Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/overview#grid-behaviors
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — Fluid, Fixed & Hybrid Grid Behaviors

Choose grid behavior based on **user intent** when screen space grows:
- **See more content *inside* each item** (editorial, dashboards, charts, media) → **Fluid columns** (fixed column count, scale box size).
- **See *more items* at once** (tile walls, toolbar icons) → **Fixed boxes** (grow column count, tile & wrap).

## 1. Fluid Columns & Between-Breakpoint Rule
- Within a breakpoint, column count is fixed; **at breakpoint boundaries**, column width is an exact mini-unit multiple.
- ***In between* breakpoints:** Actual column width is a **percentage of the grid area — NOT a mini-unit multiple**. Content scales fluidly.
- **Trap:** Never quantize fluid column widths to 8px steps at arbitrary intermediate viewport widths.

## 2. Fixed Boxes
- Start from a base size on the fixed sizing scale and multiply as needed (preserving aspect ratios).
- Tiles wrap *"like text"*; **column count is not known in advance**; overflowing tiles wrap to the next line **or truncate with overflow scroll**.

## 3. Hybrid Boxes (No Aspect Ratios)
Hybrid boxes obey different scaling rules on each axis — **aspect ratios never apply**. Size fixed axes with the sizing scale; fluid grid axes with column multiples.

| Component | Width | Height |
|---|---|---|
| **Header** | `Fluid (Grid)` | `Fixed (m.u.)` |
| **Toolbar** | `Fluid (Grid)` | `Fixed (m.u.)` |
| **Side Panel** | `Fixed` | `Fluid (Grid)` |
| **Menu** | `Fixed` | `Fluid (Content)` |
| **Content** | `Fixed` | `Fluid (Content)` |
| **Data Table** | `Fluid (Grid)` | `Fluid (Content)` |

*(Note: `Data Table` has two fluid axes yet is still classified **Hybrid** — grid-driven width × content-driven height.)*

## Example (CSS Hybrid UI Shell)
```css
.cds-header     { width: 100%; height: 48px; }      /* Fluid (Grid) x Fixed (6 m.u.) */
.cds-side-panel { width: 256px; height: 100%; }     /* Fixed x Fluid (Grid) */
.cds-data-table { width: 100%; height: auto; }      /* Fluid (Grid) x Fluid (Content) */
```
