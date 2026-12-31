---
id: fluent-2:grid-types
system: fluent-2
topic: grid-types
spec_version: "Fluent 2 Layout"
source_url: https://fluent2.microsoft.design/layout
retrieved_at: 2026-12-31
status: active
---

# Microsoft Fluent 2 — Four Grid Types

Combine columns, gutters, and margins into one of four repeatable grid archetypes matching the content shape.

## 1. Baseline Grid
- Dense horizontal rows providing alignment and spacing guidelines for **text**.
- Aligning baselines to a **specific absolute grid** establishes vertical rhythm for easy scanning.
- **Especially useful when content spans multiple columns.**

## 2. Column Grid
- Most common layout for **web applications**.
- Splits the frame into evenly spaced vertical fields; typically **12 columns**, cleanly divisible into **halves (6), thirds (4), fourths (3), and sixths (2)** across responsive breakpoints.

## 3. Manuscript Grid
- Large continuous blocks of text framed by margins — essentially a **single-column grid**.
- Consolidates content to protect **optimal line length** and readability.

## 4. Modular Grid
- A **variation of the column grid** adding intersecting horizontal rows to form a matrix of cells (**modules**).
- Modules act either as **single units** or as **larger combined blocks** (dashboards, calendars, media grids).

## Model-Failure Traps
- Fluent 2 defines these four archetypes conceptually without hardcoding specific `ch` limits or card widths — label any concrete CSS pixel/`ch` measures as illustrative implementation choices.
- Stretching long-form prose across all 12 columns of an ultra-wide screen instead of using a Manuscript grid.

## Example (Illustrative CSS Patterns)
```css
/* Illustrative values — Fluent 2 does not hardcode 68ch or 240px */
.f2-manuscript { max-width: 68ch; margin-inline: auto; padding-inline: var(--f2-size-240); }
.f2-modular {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  grid-auto-rows: minmax(160px, auto);
  gap: var(--f2-size-160);
}
```
