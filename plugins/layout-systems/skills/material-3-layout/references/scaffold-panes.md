---
id: material-3:scaffold-panes
system: material-3
topic: scaffold-panes
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/scaffold/panes
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Scaffold Panes, Resizing & Accessibility

Panes are the primary layout containers inside the scaffold holding screens, components, and content.

## 1. Pane Count Cap & Core Invariants
- All M3 layouts display **1 to 3 visible panes** (**never more than 3**).
- Sizing roles: **Fixed** or **Flexible**. **Invariant: every layout requires at least one flexible pane.**
- Permanence: **Permanent** (side-by-side) or **Temporary** (dismissible; showing/hiding resizes adjacent panes).

| Breakpoint | Recommended Panes | Other Supported |
|---|---:|---|
| Compact (`<600dp`) | `1` | — |
| Medium (`600–839dp`) | `1` | `2` |
| Expanded (`840–1199dp`) | `2` | `1` |
| Large (`1200–1599dp`) | `2` | `1` |
| Extra-large (`1600dp+`) | `2` | `1, 3` |

## 2. Two-Pane & Three-Pane Architectures
- **Split-pane (foldables & dynamic):** Keeps the **spacer visually centered**.
  - *Bottom nav or no nav:* Both panes = **50%** each.
  - *Navigation rail or drawer:* Navigation subtracts from **only one pane** → **`nav + pane 1 = 50%`**, **`pane 2 = 50%`**. *(M3 Expressive: prefer expanded nav rail over drawer.)*
- **Fixed-and-flexible (Expanded+):** Fixed and flexible panes can sit in **either order**; fixed pane is often temporary (side sheet or light list).
- **Three-pane Extra-large (`1600dp+`):** Uses a **standard side sheet** as the 3rd pane. Expanded nav rail can **remain visible**, **collapse**, or **hide completely**. Fixed pane recommended width: **`412dp`**; side sheet default max width: **`400dp`**.

## 3. Drag Handles, Snap Widths & Resize Persistence
- **Drag handles:** Split-pane adjusts freely or snaps; fixed-and-flexible drag handle can **fully collapse/expand** the fixed pane (1↔2 toggle). Supports **tap, double-tap, or long-press** toggles.
- **Recommended snap widths (Expanded+):** **`360dp`**, **`412dp`**, and **split-pane centered spacer**.
- **Persistent resize (default):** Remembers width across **app close** AND **breakpoint changes** (collapsed 2→1 stays full-width after switching breakpoints).
- **Temporary resize (Supporting Pane):** Does **not** persist; resets to default when closed and reopened.

## 4. Display Modes, Adaptation & XR
- **Display modes:** **Co-planar** (side-by-side persistent tools), **Floating** (above larger panes; temporary dialogs stay floating at all breakpoints), **Docked** (edge-pinned above panes, one edge extends past screen edge, e.g., bottom sheet).
- **Adaptation strategies:** **Show and hide**, **Levitate**, **Reflow**.
- **Android XR Spatial Panels:** Disconnected panels need **explicit containment** against any background; inner content may use implicit grouping.

## 5. Accessibility Focus Rules
- **Co-planar:** Focus order matches visual arrangement.
- **Modal floating:** Blocks background; auto-focuses first element; returns focus to trigger on close (or next logical element if auto-triggered); dismisses on outside interaction.
- **Non-modal floating:** Background stays interactive; focus moves freely inside logical reading order.
- **Docked:** Same modal/non-modal rules + visual focus order.

## Example (CSS Split-Pane Nav Compensation)
```css
/* nav rail + pane 1 = 50% of window; pane 2 = 50% */
.m3-split-pane {
  display: grid;
  grid-template-columns: 80px minmax(0, calc(50% - 80px)) minmax(0, 50%);
}
```
