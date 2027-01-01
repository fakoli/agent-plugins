---
name: material-3-layout
description: Apply Material Design 3 adaptive layout architecture across Android, Jetpack Compose, Flutter, and Web. Covers scaffold (bars, rails, XR orbiters, 1–3 panes & snap resizing), 5 breakpoints, canonical layouts (Feed, List-Detail, Supporting Pane, Levitate), 9-slot rulers, opt-in density (0..-3, dp math), and bidirectionality/RTL rules.
---

# Material Design 3 Layout

Build adaptive Material 3 interfaces by composing **safety regions, bars, rails, and 1–3 panes** across **5 breakpoints**, starting from canonical layouts (**Feed, List-Detail, Supporting Pane, Levitate**) aligned on **9-slot global rulers**.

## Spatial Thesis

Before changing layout code, state:
1. **Canonical archetype:** Feed, List-Detail (parent-child), Supporting Pane (~2/3 + 360dp contextual), or Levitate floating overlay.
2. **Scaffold anatomy:** Safety regions, bars (single-pane or full-window), rails (compact top/bottom or large 4-side), and 1–3 panes (`>=1` flexible).
3. **Breakpoint transition plan:** Across `<600`, `600–839`, `840–1199`, `1200–1599`, and `1600+ dp`, what gets revealed, divided, resized, repositioned, and swapped.
4. **Density & RTL contract:** Opt-in density step (never auto-changing), explicit vs. implicit grouping, and logical `leading`/`trailing` mirroring exceptions.

## Token-Efficient Lookup

Resolve `<plugin-root>` as `../..` from this skill folder:

```bash
python3 "<plugin-root>/scripts/layout_ref.py" index --system material-3
python3 "<plugin-root>/scripts/layout_ref.py" get material-3:scaffold-panes
python3 "<plugin-root>/scripts/layout_ref.py" doc material-3/density
python3 "<plugin-root>/scripts/layout_ref.py" tokens material-3 --section bidirectionality_rtl
```

*Shell unavailable fallback:* Read `data/tokens.json` or the routed `references/<topic>.md` file directly from this skill directory.

## Component Routing Table (12 Atomic Offline Docs)

| Component / Topic | Entry ID | Offline Reference |
|---|---|---|
| Scaffold overview, top/bottom bars & safety regions | `material-3:layout-scaffold` | [references/scaffold-bars.md](references/scaffold-bars.md) |
| Compact top/bottom rails, 4-side large rails & XR orbiters | `material-3:scaffold-rails` | [references/scaffold-rails.md](references/scaffold-rails.md) |
| 1–3 panes, 50% split math, 412/400dp XL, snap widths & focus | `material-3:scaffold-panes` | [references/scaffold-panes.md](references/scaffold-panes.md) |
| 5 width breakpoints, height breakpoints & nav swap tracks | `material-3:breakpoints` | [references/breakpoints.md](references/breakpoints.md) |
| Canonical Feed layout across breakpoints | `material-3:canonical-feed` | [references/canonical-feed.md](references/canonical-feed.md) |
| Canonical List-Detail, Back vs. selection & transitions | `material-3:canonical-list-detail` | [references/canonical-list-detail.md](references/canonical-list-detail.md) |
| Canonical Supporting Pane (~2/3 + 360dp / bottom sheet) | `material-3:canonical-supporting-pane` | [references/canonical-supporting-pane.md](references/canonical-supporting-pane.md) |
| Custom layering & Levitate floating task panes | `material-3:layered-levitate` | [references/layering-levitate.md](references/layering-levitate.md) |
| 4/8/12 column grids & 9-slot global rulers (`Ruler` API) | `material-3:grids-and-rulers` | [references/grids-and-rulers.md](references/grids-and-rulers.md) |
| Explicit vs. implicit grouping, Gestalt cues & focal space | `material-3:spacing-grouping` | [references/spacing-and-grouping.md](references/spacing-and-grouping.md) |
| Information density, `0..-3` scaling (`-4dp`), `48dp` floor & `dp` math | `material-3:density` | [references/density.md](references/density.md) |
| Bidirectionality, RTL mirroring & script/media exceptions | `material-3:bidirectionality-rtl` | [references/bidirectionality-rtl.md](references/bidirectionality-rtl.md) |

## Core Guardrails (Material 3 Floor)

- **Pane invariants:** Max **3 visible panes** with **≥1 flexible**; split-pane centers the spacer (`nav + pane1 = 50%`); XL 3-pane uses `412dp` fixed + `400dp` max side sheet.
- **Equivalent swaps only:** Nav Bar ↔ Collapsed Rail; Modal Expanded Rail ↔ Standard Expanded Rail; Bottom Sheet ↔ Menu; Full-screen/Basic Dialog ↔ Basic Dialog.
- **List-Detail & Supporting Pane discipline:** Back button in 1-pane only, selection state in 2-pane only; Supporting Pane is fixed `360dp` side (Expanded+) with temporary resizing.
- **Density safety:** Never auto-change density across breakpoints/orientation; steps `0..-3` (`-4dp`), fixed text size, opt-in below `48×48dp/CSS px`, never on dropdown menus, snackbars, or dialogs; revert controls stay `48×48`.
- **RTL correctness:** Use logical `leading`/`trailing` with both alignment & directionality; keep media players always LTR, circular time clockwise, Hebrew timelines/linear progress LTR, and Persian/Urdu charts LTR (`?` mirrored).

## Verification Checklist

- [ ] Breakpoints transition cleanly across `<600`, `600–839`, `840–1199`, `1200–1599`, and `1600+ dp` with prose at `40–60ch`.
- [ ] Safety regions hold no primary content; bars sit outside safety regions; rails occupy compact & large slots appropriately.
- [ ] Pane count ≤3 with ≥1 flexible pane; drag handles/resizing honor persistence & accessibility focus rules.
- [ ] Density stays opt-in with `48×48dp` hit targets preserved around smaller visual icons/buttons.
- [ ] RTL mirrors canonical layouts, badges, toolbars, rails, chips, and swipes while respecting non-mirroring exceptions.
