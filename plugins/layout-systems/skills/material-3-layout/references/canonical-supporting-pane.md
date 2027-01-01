---
id: material-3:canonical-supporting-pane
system: material-3
topic: canonical-supporting-pane
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/canonical-examples/supporting-pane
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Canonical Supporting Pane Layout

Organize a screen into a **primary focus pane (~2/3 width)** and a **secondary supporting pane (~1/3)** whose content is **only meaningful relative to the primary content** (productivity, document editing + comments, course/video player + lessons / "up next").

*(If secondary content represents an independent parent-child list, use **List-Detail** instead.)*

## 1. Placement & Width Across Breakpoints

| Breakpoint | Supporting Pane Placement | Pane Width | Component Pattern |
|---|---|---|---|
| **Compact** (`<600dp`) | **Below** focus pane | Flexible | Stacked section or **bottom sheet** to keep primary focus |
| **Medium** (`600–839dp`) | **Below** focus pane | Flexible | Horizontal row of cards below focus pane |
| **Expanded+** (`840dp+`) | **Leading or trailing side** | **Fixed `360 dp`** | Side panel beside ~2/3 primary focus pane |

*(In **RTL** locales, the supporting pane mirrors to the opposite side — e.g., left of primary content.)*

## 2. Resizing Behavior
- Supporting pane layouts typically use **temporary resizing** (does not persist across close/reopen; resets to default).

## Model-Failure Traps
- Splitting a supporting pane 50/50 like equal peers instead of keeping primary focus ~2/3 and supporting fixed `360 dp` on Expanded+.
- Using Supporting Pane for inbox/conversation navigation that belongs in List-Detail.

## Example (CSS Grid)
```css
.m3-supporting-layout {
  display: grid;
  gap: 24px;
  grid-template-columns: 1fr;
}
@media (min-width: 840px) {
  .m3-supporting-layout {
    grid-template-columns: minmax(0, 1fr) 360px;
    align-items: start;
  }
}
```
