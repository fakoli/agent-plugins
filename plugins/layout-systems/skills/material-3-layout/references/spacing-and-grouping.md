---
id: material-3:spacing-grouping
system: material-3
topic: spacing-and-grouping
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/grids-spacing/spacing
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Expressive Spacing & Grouping

Spacing groups content, directs attention, and shapes product personality: denser feels serious and focused; spacious feels calm and open. Desktop layouts should open up spacing beyond tight mobile gaps.

## 1. Explicit vs. Implicit Grouping
- **Explicit grouping:** Outlines, dividers, shadows, and card enclosures for unmistakable boundaries or interactive items (list rows with dividers, outlined contact cards).
- **Implicit grouping:** Tight proximity and open surrounding space — no lines or shadows needed (image carousels, photo + caption).

## 2. Four Gestalt Attention Cues
1. **Rhythm:** Consistent horizontal/vertical spacing between related items even when heights vary.
2. **Similarity:** Uniform sizes and aligned leading edges for avatars, icons, and thumbnails even when source image aspect ratios differ.
3. **Proximity:** Place actions (e.g., *Reply / Reply all*) directly beside the content they affect.
4. **Continuity:** Place related controls (e.g., size selection chips) in one unified row/container.

## 3. Spacing as Expression
- **Focal points:** Pair generous spacing with the **brightest surfaces** and keep carousel/category/title locations consistent across pages.
- **Negative space:** Let open space frame headers and key actions to give them emphasis.

## Example (CSS)
```css
.m3-implicit-carousel { display: flex; gap: 8px; padding-block: 16px 24px; }
.m3-explicit-card {
  border: 1px solid var(--md-sys-color-outline-variant);
  border-radius: 12px;
  padding: 16px;
  display: grid;
  gap: 12px;
}
.m3-action-cluster { display: flex; gap: 8px; margin-top: 8px; }
```
