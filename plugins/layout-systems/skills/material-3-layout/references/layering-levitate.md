---
id: material-3:layered-levitate
system: material-3
topic: layering-levitate
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/canonical-examples/overview
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Layering & Levitate Strategy

Build advanced custom layouts on top of canonical layouts or layered scaffold panes using M3's **levitate** adaptive strategy.

## 1. Purpose & Use Cases
Float a focused task-oriented pane above underlying context so users finish a short subtask without losing orientation:
- Reviewing a **shopping basket** above a product catalog
- Responding to **comments**
- Creating a **calendar event**

## 2. Floating & Docked Behavior Across Breakpoints
- **Large screens:** Floating panes are the **default**, and the **scrim behind a floating pane is optional**.
- **Docked pane transitions:** A Compact docked pane (e.g., bottom sheet) can adapt to **floating OR co-planar** at Medium & Expanded, and should consider becoming **co-planar** on Large screens.
- **Custom drag/resize:** Floating panes may be dragged or resized, **provided accessible keyboard/button controls exist** for the same actions.

## 3. Accessibility Focus Rules
- **Modal floating:** Blocks background interaction; auto-focuses first element; returns focus to trigger on close (or next logical element if auto-triggered); dismisses on outside interaction.
- **Non-modal floating:** Leaves background interactive; focus moves freely inside logical reading order.

## Example (CSS Logical Overlay)
```css
.m3-levitate-pane {
  position: fixed;
  inset-block: 24px;
  inset-inline-end: 24px;
  width: min(400px, calc(100vw - 32px));
  border-radius: 28px;
  background: var(--md-sys-color-surface-container-high);
  box-shadow: 0 8px 24px rgb(0 0 0 / 0.18);
  z-index: 40;
}
```
