---
id: carbon:designing-with-space
system: carbon
topic: designing-with-space
spec_version: "IBM Carbon Spacing Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview#designing-with-space
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — Designing with Space

Every pixel of empty space should be intentional — creating relationships, visual hierarchy, and comfortable pacing for complex enterprise UIs.

## 1. Creating Relationships
- **Proximity:** Elements near each other read as meaningfully related; more space weakens the connection.
- **Equal-weight cadence:** Repeating the same spacing pattern signals related pieces with **equal weight**.
- **Divider-free sections:** Intentional space groups sections without lines or extra borders.

## 2. Creating Hierarchy
- Elements with **more surrounding space** feel higher in importance than tightly packed ones.
- Step space progressively downward as headings descend (`h1` → `h2` → `h3` → `p`).
- **Item-blindness trap:** Elements packed too close together can be **overlooked individually** — users see the group without processing each item.

## 3. White Space in Enterprise Screens
- Individual UI **sections** (tables, metric rows, property lists) **are allowed to be dense**.
- The **whole page must not be crowded** — surround dense modules with resting white space so the eye can process information without overwhelm.

## Example (CSS Heading Rhythm)
```css
.cds-doc h1 { margin-block: var(--cds-spacing-10) var(--cds-spacing-07); }
.cds-doc h2 { margin-block: var(--cds-spacing-09) var(--cds-spacing-05); }
.cds-doc h3 { margin-block: var(--cds-spacing-07) var(--cds-spacing-04); }
.cds-doc p  { margin-block: 0 var(--cds-spacing-05); max-width: 66ch; }
```
