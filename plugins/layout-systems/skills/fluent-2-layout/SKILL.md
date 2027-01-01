---
name: fluent-2-layout
description: Apply Microsoft Fluent 2 layout principles across Web React, iOS, and Android. Covers spacing and proximity hierarchy, the 17-token 4px global spacing ramp (sizeNone–size560, no size440, 2/6/10 icon steps), grid anatomy and 4 grid types, opposite-axis alignment, 6 breakpoints (inclusive CSS queries), and 5 responsive techniques.
---

# Microsoft Fluent 2 Layout

Use space intentionally to create relationships, elevate priority, and guide confident decisions using Fluent 2's **4px global spacing ramp**, **3 grid elements + regions**, **4 grid types**, **axis-explicit alignment**, and **5 responsive techniques**.

## Spatial Thesis

Before changing layout code, state:
1. **Proximity & empty-space hierarchy:** What groups tightly (or via equal-weight spacing cadence) vs. earns extra white space.
2. **Grid archetype:** Baseline (multi-column text), 12-Column (web apps), Manuscript (prose), or Modular (cell matrix) — plus fixed, stretch, or hybrid scaling.
3. **Alignment discipline:** Vertical (horizontal plane) vs. Horizontal (vertical edges), Object (center variable icons, left-align text), or Central (spotlight).
4. **Responsive plan:** Which of **Reposition**, **Resize**, **Reflow**, **Show/Hide**, and **Re-architect** fires across `small`–`xxx-large`.

## Token-Efficient Lookup

Resolve `<plugin-root>` as `../..` from this skill folder:

```bash
python3 "<plugin-root>/scripts/layout_ref.py" index --system fluent-2
python3 "<plugin-root>/scripts/layout_ref.py" get fluent-2:spacing-ramp
python3 "<plugin-root>/scripts/layout_ref.py" doc fluent-2/breakpoints-and-composition
python3 "<plugin-root>/scripts/layout_ref.py" tokens fluent-2 --section spacing_ramp
```

*Shell unavailable fallback:* Read `data/tokens.json` or the routed `references/<topic>.md` file directly from this skill directory.

## Component Routing Table (7 Atomic Offline Docs)

| Component / Topic | Entry ID | Offline Reference |
|---|---|---|
| Proximity, equal-weight patterns, empty-space hierarchy & optical rhythm | `fluent-2:spacing-hierarchy` | [references/spacing-and-proximity.md](references/spacing-and-proximity.md) |
| 17-token 4px ramp (`sizeNone`–`size560`), `2/6/10` icons, touch targets | `fluent-2:spacing-ramp` | [references/global-spacing-ramp.md](references/global-spacing-ramp.md) |
| 3 grid elements (columns/gutters/margins), regions & scaling models | `fluent-2:grid-anatomy` | [references/grid-anatomy.md](references/grid-anatomy.md) |
| 4 grid types (Baseline, 12-Column, Manuscript, Modular) | `fluent-2:grid-types` | [references/grid-types.md](references/grid-types.md) |
| Opposite-axis model + Vertical/Horizontal/Object/Central alignment | `fluent-2:alignment-model` | [references/alignment-system.md](references/alignment-system.md) |
| 6 breakpoints (dead-zone quirk), Responsive vs. Adaptive/Hybrid | `fluent-2:breakpoints-composition` | [references/breakpoints-and-composition.md](references/breakpoints-and-composition.md) |
| 5 responsive techniques (Reposition/Resize/Reflow/Show-Hide/Re-architect) | `fluent-2:responsive-techniques` | [references/responsive-techniques.md](references/responsive-techniques.md) |

## Core Guardrails (Fluent 2 Floor)

- **No `size440` & suffix math:** Ramp jumps `size400` (`40`) → `size480` (`48`); suffix = `value × 10` (`size160` = `16`, not `160px`); `2/6/10` exist strictly for icon padding alignment; measured from bounding boxes (`iOS PT`, `Android DP`, `Web React PX`).
- **Optical rhythm over blind repetition:** Adjust spacers when fixed gaps break left-aligned text next to variable icons.
- **Avoid 1px breakpoint dead zones:** Derive inclusive mobile-first `min-width` queries from the `Range` column — never copy upstream strict `<`/`>` literally.
- **Opposite-axis alignment check:** Vertical alignment moves items vertically onto one horizontal plane; Horizontal aligns left/center/right edges.
- **Touch targets:** Protect `44×44` (iOS/Web) and `48×48` (Android).

## Verification Checklist

- [ ] All spacing tokens exist in the 17-step ramp (no `size440`, `size140`, `size600`).
- [ ] Grouping uses proximity/cadence first; high-priority items receive generous breathing room.
- [ ] Icon+text lists center icons in a fixed slot and left-align text along one vertical edge.
- [ ] Inclusive media queries cover `320–479` through `1920+` with zero 1px dead zones.
- [ ] Mobile touch targets satisfy `44×44` (iOS/Web) and `48×48` (Android).
