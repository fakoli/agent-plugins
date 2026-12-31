---
id: fluent-2:responsive-techniques
system: fluent-2
topic: responsive-techniques
spec_version: "Fluent 2 Layout"
source_url: https://fluent2.microsoft.design/layout
retrieved_at: 2026-12-31
status: active
---

# Microsoft Fluent 2 — Five Responsive Techniques

Responsive design operates by **scaling, rearranging, and showing more or less content** (text or images) across window sizes, platforms, and orientations.

## The Five Techniques

| Technique | Action | Canonical Fluent 2 Example & Nuance |
|---|---|---|
| **Reposition** | Alter the position of page elements | Vertically stacked blocks move **horizontally** as width grows, following a natural **left-to-right reading order** to balance composition and retain focus. |
| **Resize** | Adjust size and margins of page elements | Reveal more above the fold and reduce scrolling. **Full-width hero** stretches across the window while **content beneath also stretches using *different margins*** for compositional variety and hierarchy. |
| **Reflow** | Optimize the flow of page elements | Considering **window size and orientation**, a single column of text reflows into **two columns** on a wider screen to display more **“above the fold.”** |
| **Show/hide** | Optimize content density for size & orientation | Small screen categories show lean essentials (**image, title, link**) *“so more of them can be seen and help the user focus.”* Larger screens add **persona, date, and short description**. |
| **Re-architect** | Fork or collapse architecture | **“Progressive disclosure” across window size and orientation:** expanding the window displays a **list beside its details**; smaller screens collapse to focus on key info. |

## Reposition vs. Reflow & Model Traps
- **Reposition** moves *discrete blocks* into horizontal reading order; **Reflow** splits *flowing content* (like text) across additional columns.
- Never use **Show/hide** to strip essential actions without an accessible path to reach them.

## Example (CSS Reposition + Show/Hide + Re-architect)
```css
.f2-split { display: grid; grid-template-columns: 1fr; gap: var(--f2-size-160); }
.f2-card-meta-extra { display: none; }
@media (min-width: 640px) {
  .f2-card-meta-extra { display: flex; gap: var(--f2-size-80); } /* Show/hide */
}
@media (min-width: 1024px) {
  .f2-split { grid-template-columns: 320px 1fr; gap: var(--f2-size-240); } /* Re-architect */
}
```
