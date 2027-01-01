---
id: fluent-2:breakpoints-composition
system: fluent-2
topic: breakpoints-and-composition
spec_version: "Fluent 2 Layout"
source_url: https://fluent2.microsoft.design/layout
retrieved_at: 2026-12-31
status: active
---

# Microsoft Fluent 2 — Breakpoints & Layout Composition

Responsive design adapts to **screen size, platform, and orientation** while giving users **equal access to information**. Breakpoint ranges represent a consistent subset of common dimensions — they do not target every individual device.

## 1. Six Size Classes & Upstream Table Quirk

| Size Class | Authoritative Range (px) | Upstream Column 3 (Verbatim) | Safe CSS Query (Mobile-First) |
|---|---|---|---|
| `small` | `320–479` | `< 479 pixels` | Base (`<= 479px`, covers `<320px`) |
| `medium` | `480–639` | `< 639 pixels` | `@media (min-width: 480px)` |
| `large` | `640–1023` | `< 1023 pixels` | `@media (min-width: 640px)` |
| `x-large` | `1024–1365` | `> 1024 pixels` | `@media (min-width: 1024px)` |
| `xx-large` | `1366–1919` | `> 1366 pixels` | `@media (min-width: 1366px)` |
| `xxx-large` | `1920 and up` | `> 1920 pixels` | `@media (min-width: 1920px)` |

> **Model-Failure Trap (1px Dead Zones):** The upstream Fluent 2 table prints strict `<` and `>` symbols in Column 3. Copying those literally creates 1px dead zones at `479`, `639`, `1023`, `1024`, `1366`, and `1920px` (and ignores `<320px`). Always derive **non-overlapping inclusive** media queries from the `Range` column.

## 2. Composing Layouts: Responsive vs. Adaptive vs. Hybrid
- **Responsive:** **One fluid layout** using media queries — *"build a feature one time and expect it to work across all screen sizes."*
- **Adaptive:** **Multiple fixed layout sizes** selected via media queries **plus additional markup based on device capabilities** — explicitly defined by Fluent 2 as **“progressive enhancement.”**
- **Hybrid:** A mix of responsive fluid grids inside adaptive breakpoint shells is often the best choice.

## Example (Non-Overlapping Inclusive CSS Queries)
```css
/* small: base (<= 479px) */
@media (min-width: 480px)  { /* medium: 480–639px */ }
@media (min-width: 640px)  { /* large: 640–1023px */ }
@media (min-width: 1024px) { /* x-large: 1024–1365px */ }
@media (min-width: 1366px) { /* xx-large: 1366–1919px */ }
@media (min-width: 1920px) { /* xxx-large: 1920px+ */ }
```
