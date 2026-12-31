---
id: carbon:vertical-rhythm-components
system: carbon
topic: vertical-rhythm-and-components
spec_version: "IBM Carbon 2x Grid Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/2x-grid/overview#vertical-rhythm
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — Vertical Rhythm & Component Sizing

## 1. Vertical Rhythm
- Apply the **fixed sizing scale** to top or bottom box margins to set rhythmic spacing between sections.

## 2. Figma & Design-Tool Text-Box Hygiene (Critical Traps)
1. **Remove default text-box padding:** Some design tools pad text boxes by default — strip it so type sits flush against the box padding edge.
2. **Figma `Auto height` mandate:** *"In Figma, always use **'Auto height'** in the Text panel to ensure the text box fits with the content. Spacer snaps to the text box."* Fixed-height text boxes trap invisible slack that ruins vertical rhythm.
3. **Spacer-to-text-box vs. mini-unit snapping:** *"Mini unit is the guide when needed. **Spacer snaps to the text box and does not necessarily need to snap to the mini unit.**"* Do **not** distort inter-element gaps trying to force every text baseline onto an 8px lattice.

## 3. Component Sizing & Minor Scale
- Components are fixed, fluid, or most often **hybrid** (`fixed height × fluid width`).
- When **interior component space is cramped**, use the **minor sizing scale** (`2px`, `4px`, `8px`, `12px`).
- Applying consistent interior spacing creates **emergent grids** (e.g., vertically aligned checkboxes and radio buttons automatically read as a crisp grid).

## Example (CSS Component Rhythm)
```css
.cds-section { margin-block-end: var(--cds-spacing-09); } /* 48px (6 m.u.) */
.cds-field   { display: grid; gap: var(--cds-spacing-02); } /* minor 4px interior gap */
.cds-field label { line-height: 1.25; } /* hug content like Figma Auto height */
```
