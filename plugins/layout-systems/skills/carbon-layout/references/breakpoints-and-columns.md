---
id: carbon:breakpoints-16-col
system: carbon
topic: breakpoints-and-columns
spec_version: "IBM Carbon 2x Grid Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/overview#breakpoints
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — 5 Standard Breakpoints (4 / 8 / 16 Columns)

Carbon doubles column count across breakpoints while keeping exact mini-unit alignment at every boundary:
**`breakpoint_px = (2 × margin_px) + (columns × col_px)`**.

## 1. Breakpoint Table

| Breakpoint | px / rem | Grid Area | Columns | Col % | Col Width | Col m.u. | Padding | Margin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Small** | `320 / 20` | `320 px` | `4` | `25%` | `80 px` | `10×` | `16 px` | **`0 px`** |
| **Medium** | `672 / 42` | `640 px` | `8` | `12.5%` | `80 px` | `10×` | `16 px` | `16 px` |
| **Large** | `1056 / 66` | `1024 px` | **`16`** | `6.25%` | **`64 px`** | `8×` | `16 px` | `16 px` |
| **X-Large** | `1312 / 82` | `1280 px` | **`16`** | `6.25%` | `80 px` | `10×` | `16 px` | `16 px` |
| **Max** | `1584 / 99` | `1536 px` | **`16`** | `6.25%` | `96 px` | `12×` | `16 px` | **`24 px`** |

## 2. Notable Traps & Custom Breakpoints
- **Do NOT replace with Tailwind/Bootstrap values** (`640/768/1024/1280/1440`) — they break mini-unit boundary sync.
- **Large column-width dip:** When columns double `8 → 16` at `1056 px`, column width drops **`80 px → 64 px`**.
- **Edge margins:** `Small` uses **`0 px`** margin (not `16 px`); `Max` steps up to **`24 px`** (`3 m.u.`).
- **Testing:** Test designs and code explicitly at all 5 standard breakpoints.
- **Custom breakpoints:** Permitted via custom media queries/CSS rules (see `@carbon/grid` package).

## Example (Carbon React)
```tsx
import { Grid, Column } from '@carbon/react';

export function DashboardRow() {
  return (
    <Grid>
      <Column sm={4} md={8} lg={10} xlg={12}><PrimaryChart /></Column>
      <Column sm={4} md={8} lg={6}  xlg={4}><MetricSummary /></Column>
    </Grid>
  );
}
```
