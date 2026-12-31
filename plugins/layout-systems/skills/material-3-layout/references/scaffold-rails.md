---
id: material-3:scaffold-rails
system: material-3
topic: scaffold-rails
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/scaffold/rails
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Scaffold Rails & XR Orbiters

Rails occupy the next structural level after bars — creating perimeter space around panes (or floating above them), immediately adjacent to bars.

## 1. Compact Screens (`< 600dp`)
Rails exist on compact screens too — in **top and bottom rail slots** (not only vertical desktop sidebars):
- **Toolbars** (e.g., floating toolbar positioned above the bottom navigation bar)
- **Chat input bars**
- **FABs** (floating action buttons)
- Other **primary controls** tied directly to the current screen

## 2. Larger Screens (`600dp+` / Expanded+)
Rails can appear on **all four sides** (leading, trailing, top, bottom):
- **Leading side rail:** Hosts the **navigation rail** (collapsed or expanded).
- **Trailing side rail ("companion rail"):** Holds supporting actions or controls that modify or relate to the pane's content — e.g., a **vertical toolbar**.

## 3. Android XR Orbiters
- In **Android XR full space**, rail components can adapt into **orbiters** that float **outside** the visible content area/main pane (e.g., a navigation rail orbiting beside the primary spatial panel).

## Model-Failure Traps
- Treating M3 rails as "desktop-only left navigation strips" and leaving compact floating toolbars, chat inputs, or trailing companion rails unmodeled.

## Example (CSS Responsive Rail Slots)
```css
.m3-rail-layout {
  display: grid;
  grid-template-areas: "pane" "bottom-rail" "nav";
  grid-template-rows: 1fr auto auto;
}
@media (min-width: 840px) {
  .m3-rail-layout {
    grid-template-areas: "nav-rail pane companion-rail";
    grid-template-columns: 80px minmax(0, 1fr) 72px;
    grid-template-rows: 1fr;
  }
}
```
