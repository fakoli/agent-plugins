---
id: material-3:breakpoints
system: material-3
topic: breakpoints
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/breakpoints
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Breakpoints & Component Swapping

Breakpoints (formerly *window size classes*) are opinionated window widths where layout adapts to available space, ergonomics, and device conventions. **Design for breakpoints, never device models.**

## 1. Five Width Breakpoints (+ Android Height)

| Breakpoint | Width (`dp`) | Common Devices | Panes | Navigation | Communication | Action |
|---|---|---|---|---|---|---|
| **Compact** | `< 600` | Portrait phone, closed foldable, split-screen | `1` | Nav bar, modal expanded rail | Simple / Full-screen dialog | Bottom sheet |
| **Medium** | `600–839` | Portrait tablet, unfolded foldable portrait | `1` (rec.) or `2` (low-density) | Nav bar, collapsed/modal expanded rail | Simple dialog | Menu |
| **Expanded** | `840–1199` | Landscape phone/tablet/foldable, desktop | `1` or `2` (rec.) | Collapsed, modal, or standard expanded rail | Simple dialog | Menu |
| **Large** | `1200–1599` | Laptop, desktop | `1` or `2` (rec.) | Modal or standard expanded rail | Simple dialog | Menu |
| **Extra-large** | `1600+` | Desktop, ultra-wide | `1–3` (rec. `2`) | Modal or standard expanded rail | Simple dialog | Menu |

*(Android also offers Compact/Medium/Expanded **height** breakpoints for unusually short or tall windows.)*

## 2. Five Adaptation Questions
1. **Reveal:** Open collapsed rails or show a second pane (e.g., conversation beside inbox).
2. **Divide:** Keep Medium 2-pane **only for low-density views** (e.g., settings); keep immersive tasks (video calls, movies, games) single-pane even at Expanded.
3. **Resize:** Expand cards, feeds, lists, and margins while maintaining **40–60 characters per line** for body prose.
4. **Reposition:** Shift bottom actions to the leading edge; anchor icons/labels inside scaling controls.
5. **Swap:** Exchange **only functionally equivalent** components — never swap a button for a menu or chip.

## 3. Two Navigation Swap Tracks & Swappable Components
- **Track 1:** `Navigation bar` (Compact) ↔ `Collapsed navigation rail` (Medium / Expanded)
- **Track 2:** `Modal expanded navigation rail` (Compact / Medium) ↔ `Standard expanded navigation rail` (Expanded+)
- **Communication:** `Basic or full-screen dialog` (Compact) ↔ `Basic dialog` (Medium+)
- **Supplemental selection:** `Bottom sheet` (Compact) ↔ `Menu` (Medium+)

## Example (Jetpack Compose)
```kotlin
val navType = when {
    windowWidthDp < 600 -> NavigationSuiteType.NavigationBar
    windowWidthDp < 1200 -> NavigationSuiteType.NavigationRail
    else -> NavigationSuiteType.NavigationDrawer
}
NavigationSuiteScaffold(layoutType = navType, navigationSuiteItems = { /* items */ }) {
    MainPanes(windowWidthDp = windowWidthDp)
}
```
