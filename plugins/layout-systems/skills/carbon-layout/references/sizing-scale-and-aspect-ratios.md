---
id: carbon:sizing-scale-ratios
system: carbon
topic: sizing-scale-and-aspect-ratios
spec_version: "IBM Carbon 2x Grid Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/overview#sizing-scale
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — Sizing Scale & Aspect Ratios

Carbon uses dual sizing scales — **fixed** and **fluid** — to size both content containers and negative space consistently.

## 1. Fixed Base Unit Scale (Mini-Unit Multiples)

| Size (px) | Mini Units | Note |
|---:|---:|---|
| `8` | `1×` | Base mini unit |
| `16` | `2×` | — |
| `24` | `3×` | — |
| `32` | `4×` | — |
| `48` | `6×` | *(5× / 40px absent here!)* |
| `64` | `8×` | *(7× / 56px absent here!)* |
| `80` | `10×` | *(9× / 72px absent here!)* |

> **Scale Cross-Contamination Trap:** `$spacing-04` (`12 px`) and `$spacing-08` (`40 px`) exist in the **Spacing Scale**, but are **NOT** in the 2x Grid **Fixed Base Unit Scale**.

## 2. Fluid Base Unit
- Base unit = **one column width**; box height is a multiple of column width matching an approved aspect ratio.
- Explicit use cases: **leading webpage sections**, **divided editorial sections**, and **modals**.

## 3. Six Approved Aspect Ratios (Portrait or Landscape)
`1:1` · `2:1` · `2:3` · `3:2` · `4:3` · `16:9`

### Official Worked `2:1` Landscape Examples
- **Fluid:** `4 columns wide × 2 column-widths tall`.
- **Fixed:** `80 px` base unit × `4` wide × `2` tall = **`320 × 160 px`**.

## Example (CSS)
```css
.cds-card-2x1-fixed { width: 320px; aspect-ratio: 2 / 1; padding: var(--cds-spacing-05); }
.cds-card-16x9      { aspect-ratio: 16 / 9; }
```
