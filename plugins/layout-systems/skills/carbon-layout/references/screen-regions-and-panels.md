---
id: carbon:screen-regions-panels
system: carbon
topic: screen-regions-and-panels
spec_version: "IBM Carbon 2x Grid Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/overview#grid-influencers
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — Screen Regions & Vertical Panel Behaviors

**Grid influencers** are persistent UI chrome elements that shape where content sits inside the responsive grid.

## 1. Seven Canonical Screen Regions
1. **Header** (global header pattern)
2. **Global sidenav**
3. **Local sidenav**
4. **Dropdown menu**
5. **Content**
6. **Footer**
7. **Dialog**

## 2. Three Vertical Panel Behaviors
**Invariant: All vertical panels expand to the full height of the browser window.**

| Panel Type | Collapsible? | Width Rule | Grid Impact & Special Rules |
|---|---|---|---|
| **Flexible** | Yes | Fixed expanded width (**not user-adjustable**) | Collapsed panel **expands on hover over any portion of it**. When expanded, either **condenses content + grid** OR **pushes content beyond the browser edge**. |
| **Fixed** | No | Static width | Exists **outside the responsive grid**. |
| **Floating** | Dismissible | Content/panel width | Floats **above primary content**; **does not affect the grid**; **conceals UI below**; **must be user-dismissible**. **Inline menus**, dropdowns, and tooltips also float. |

## Example (CSS UI Shell with Fixed/Floating Sidenav)
```css
.cds-shell { display: grid; grid-template-rows: 48px 1fr; min-height: 100dvh; }
.cds-shell__body { display: grid; grid-template-columns: 256px minmax(0, 1fr); }
@media (max-width: 1055px) {
  .cds-shell__body { grid-template-columns: 1fr; }
  .cds-sidenav { position: fixed; inset: 48px auto 0 0; width: 256px; z-index: 30; }
}
```
