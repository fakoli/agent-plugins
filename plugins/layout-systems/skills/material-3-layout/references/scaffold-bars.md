---
id: material-3:layout-scaffold
system: material-3
topic: scaffold-bars
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/scaffold/bars
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Scaffold & Bars

The **layout scaffold** structures every adaptive M3 screen into four ordered regions: **safety regions**, **bars**, **rails**, and **panes**.

## 1. Bar Placement & Spanning Scope
- Bars frame the screen edge to help people navigate through a product.
- A bar can span either a **single pane** or the **full width of the window**.
- **Top app bar:** Sits at the top of the screen, **outside (below) the safety region**; contains a **title + 1–2 essential actions** (e.g., search or back). On the web, it occupies the top bar region.
- **Bottom navigation bar:** Switches between **3–5 primary UI views** at **Compact (`<600dp`) or Medium (`600–839dp`)** breakpoints; sits at the bottom of the screen, **above the safety region**.

## 2. Safety Regions
- Located at the top and bottom edges on compact devices to reserve space for system UI (status bar, gesture navigation bar, cutouts, IME).
- Bars are placed **adjacent to** (never inside) safety regions.
- **Never place primary content inside a safety region.**

## Model-Failure Traps
- Putting primary buttons or headlines under the system status bar or gesture pill instead of anchoring bars outside the safety region.
- Stretching a phone bottom navigation bar unchanged across Expanded/Large/Extra-large (`840dp+`) widths instead of swapping to a navigation rail.

## Example (CSS Grid Scaffold)
```css
.m3-scaffold {
  display: grid;
  min-height: 100dvh;
  grid-template-areas: "bar" "pane" "nav";
  grid-template-rows: auto 1fr auto;
}
@media (min-width: 600px) {
  .m3-scaffold {
    grid-template-areas: "rail bar" "rail pane";
    grid-template-columns: 80px 1fr;
    grid-template-rows: auto 1fr;
  }
}
```
