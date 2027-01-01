---
id: fluent-2:spacing-hierarchy
system: fluent-2
topic: spacing-and-proximity
spec_version: "Fluent 2 Layout"
source_url: https://fluent2.microsoft.design/layout
retrieved_at: 2026-12-31
status: active
---

# Microsoft Fluent 2 — Spacing, Proximity & Hierarchy

Fluent 2's layout system uses space to create relationships between components, highlight what matters most, and help people make decisions comfortably on any screen.

## 1. Proximity & Equal-Weight Patterns
- **Close proximity** binds elements into a meaningfully related group; adding space weakens their perceived relationship.
- **Equal-weight spacing pattern:** Elements arranged with the **same spacing pattern** are seen as related peers with **equal weight and implied connection**.
- **Divider-free sectioning:** Used properly, space forms logical sections of content without lines or graphical dividers.

## 2. Creating Hierarchy with Empty Space
- Elements surrounded by **more space** draw more focus and read as **higher in importance**.
- **Tight-grouping invisibility trap:** UI elements set too close together may be **overlooked** — people notice the *group* but do not process each individual item.
- **Cognitive rest:** Overly dense layouts are disorienting and overwhelming; white space lets the eye rest and establishes a **roomy visual rhythm**.

## 3. Optical Consistency vs. Blind Repetition
Verbatim Fluent 2 rule:
> *"It’s important to use spacers as a tool for creating consistency, rather than blindly using consistent spacers."*

- **Do:** **"Adjust spacers for consistent visual rhythm"** (e.g., in lists, adjust spacers to **left-align text** and **center-align icons**).
- **Don't:** **"Don’t use the same spacers if it breaks a pattern."**

## Example (CSS Optical List Alignment)
```css
.f2-nav-item {
  display: grid;
  grid-template-columns: 24px 1fr; /* centered icon slot */
  align-items: center;
  column-gap: var(--f2-size-120);
  min-height: 44px;
  padding-inline: var(--f2-size-120);
}
.f2-nav-item__icon { justify-self: center; }
```
