---
id: material-3:canonical-feed
system: material-3
topic: canonical-feed
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/canonical-examples/feed
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Canonical Feed Layout

Use a **feed layout** to arrange large volumes of browsable items (news, photos, courses, social media) in a configurable card grid that scales from single-column to multi-column.

## 1. Space Division & Item Order
- Mix card proportions freely (e.g., a prominent lead/hero card alongside columns of smaller cards) to establish visual hierarchy.
- **Position defines item order.** Reflow items automatically when available space changes (rotation, foldable unfold, multi-window resize) without scrambling sequence.

## 2. Across Breakpoints

| Breakpoint | Layout Behavior |
|---|---|
| **Compact** (`<600dp`) | Vertical single-column stack of cards filling the full width of the pane. |
| **Medium** (`600–839dp`) | Multi-column grid (e.g., 2–4 equal-width columns) or 2 panes mixing small cards with one large card. |
| **Expanded / Large / XL** (`840dp+`) | Increase column count and/or widen column tracks for richer discovery. |

## Model-Failure Traps
- Forcing 4 cramped columns onto a `<600dp` phone screen instead of stacking full-width.
- Using inconsistent horizontal gaps between variable-height feed cards, breaking scanning rhythm.

## Example (CSS Grid)
```css
.m3-feed {
  display: grid;
  gap: 16px;
  grid-template-columns: 1fr;
}
@media (min-width: 600px) {
  .m3-feed { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .m3-feed__lead { grid-column: span 2; }
}
@media (min-width: 840px) {
  .m3-feed { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 24px; }
}
```
