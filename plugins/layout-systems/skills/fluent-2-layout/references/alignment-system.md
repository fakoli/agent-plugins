---
id: fluent-2:alignment-model
system: fluent-2
topic: alignment-system
spec_version: "Fluent 2 Layout"
source_url: https://fluent2.microsoft.design/layout
retrieved_at: 2026-12-31
status: active
---

# Microsoft Fluent 2 — Alignment System

Alignment positions **foreground active elements** into predictable visual patterns; consistent **horizontal rhythm** directly impacts legibility and ease of use.

## 1. Opposite-Axis Mental Model (Critical Trap!)
Fluent 2 explicitly warns: *"It can be easy to confuse vertical and horizontal alignment since each refers to the opposite axis when thinking of the visual positioning of elements."*
- **Tip: Consider how objects move.**
  - **Vertical alignment:** Objects move **vertically** so their **top, center, or bottom** edges sit on one **horizontal plane**.
  - **Horizontal alignment:** Objects move **horizontally** so their **left, center, or right** edges align along one **vertical line**.

## 2. All Four Alignment Types

| Type | Rule | Best For |
|---|---|---|
| **Vertical alignment** | Top, center, or bottom aligned on the same horizontal plane | Toolbars, inline form rows, icon+label rows |
| **Horizontal alignment** | Left, center, or right edges aligned vertically | Text blocks, stacked form controls, headings |
| **Object alignment** | **Center-align** inconsistent-width images, graphics, or icons; **left-align** text | Navigation lists, settings rows, media+caption lists |
| **Central alignment** | Concentrate focus toward one specific location **and away from other UI** | Empty states, dialogs, single-focus spotlights |

## Model-Failure Traps
- Confusing vertical alignment with vertical stacking (column flex layout) or mixing up Flexbox `align-items` vs. `justify-content` when `flex-direction` changes.
- Center-aligning dense multi-paragraph prose or forms where left-edge scanning is essential.

## Example (CSS Object & Central Alignment)
```css
.f2-object-row { display: flex; align-items: center; gap: var(--f2-size-120); }
.f2-object-row__media { width: 32px; height: 32px; display: grid; place-items: center; flex: none; }
.f2-object-row__text { text-align: start; }
.f2-spotlight { display: grid; place-items: center; text-align: center; padding: var(--f2-size-480); }
```
