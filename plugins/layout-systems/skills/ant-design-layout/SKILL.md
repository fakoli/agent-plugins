---
name: ant-design-layout
description: Apply Ant Design's enterprise layout spec and Flex Grid API. Covers the 1440px unified design board, Left-Right and Top-Bottom adaptation, 8px grid unit, 24-column raster (1–4 boxes, 4 handoff rules), two 8-fold Fibonacci scale arrays with 9 verified 1440px compositions, Row/Col props (gutter, flex, push/pull, span=0), and 7 breakpoints (xs–xxxl).
---

# Ant Design Layout

Craft rational, ordered enterprise web interfaces grounded in Ant Design's **"beauty of order"** — built on a **1440px unified board**, **8px grid unit**, **24-column Flex raster**, **two 8-fold scale arrays**, and **7 responsive breakpoints (`xs`–`xxxl`)**.

## Spatial Thesis

Before changing layout code, state:
1. **Board & resolution envelope:** Anchor proportions on **`1440px`** and verify scaling across **`1920`, `1440`, `1366`, and `1280px`**.
2. **Adaptation archetype:** **Left-Right** (fixed sidebar + elastic right workspace) or **Top-Bottom** (minimum side margin floor + elastic center content).
3. **24-column raster & handoff contract:** Fixed `(16 + 8n)px` gutter, `1–4` horizontal boxes, and explicit start/end columns for every block.
4. **Common scale & responsive plan:** Panel widths from Array A/B and breakpoint transitions across `xs` (`<576px`) → `xxxl` (`>=1920px`).

## Token-Efficient Lookup

Resolve `<plugin-root>` as `../..` from this skill folder:

```bash
python3 "<plugin-root>/scripts/layout_ref.py" index --system ant-design
python3 "<plugin-root>/scripts/layout_ref.py" get ant-design:grid-breakpoints
python3 "<plugin-root>/scripts/layout_ref.py" doc ant-design/grid-row-col-api
python3 "<plugin-root>/scripts/layout_ref.py" tokens ant-design --section breakpoints
```

*Shell unavailable fallback:* Read `data/tokens.json` or the routed `references/<topic>.md` file directly from this skill directory.

## Component Routing Table (6 Atomic Offline Docs)

| Component / Topic | Entry IDs | Offline Reference |
|---|---|---|
| Unified 1440px canvas, header & resolution envelope | `ant-design:unified-canvas` | [references/unified-canvas-and-resolutions.md](references/unified-canvas-and-resolutions.md) |
| Left-Right & Top-Bottom adaptation archetypes | `ant-design:adaptation-left-right`, `ant-design:adaptation-top-bottom` | [references/adaptation-archetypes.md](references/adaptation-archetypes.md) |
| 8px grid unit, 24-col raster, 1–4 boxes & 4 handoff rules | `ant-design:grid-unit-24-raster`, `ant-design:handoff-rules` | [references/24-column-raster-and-handoff.md](references/24-column-raster-and-handoff.md) |
| Two 8-fold Fibonacci arrays & 9 verified 1440px compositions | `ant-design:common-scales` | [references/common-scales-and-1440-compositions.md](references/common-scales-and-1440-compositions.md) |
| Flex `Row`/`Col` API (`gutter`, `flex`, `push`/`pull`, `span={0}`) | `ant-design:grid-row-col-api` | [references/grid-row-col-api.md](references/grid-row-col-api.md) |
| 7 breakpoints (`xs`–`xxxl`), `screen*` tokens & `useBreakpoint()` | `ant-design:grid-breakpoints` | [references/grid-breakpoints-and-responsive.md](references/grid-breakpoints-and-responsive.md) |

## Core Guardrails (Ant Design Floor)

- **Strict `Row > Col > content` nesting & `>24` wrap:** Only `Col` sits directly inside `Row`; `span={0}` → `display: none`; Global Config (`ConfigProvider` component props) is unsupported on `Row`/`Col`.
- **Fixed gutter `(16 + 8n)px`, elastic columns:** Keep gutters fixed even when columns stretch; prefer even numbers and 8px multiples.
- **4 handoff rules:** Declare (1) dynamic vs. fixed region, (2) even numbers, (3) Gutter & Column constants, (4) start/end columns for every block.
- **7 breakpoints (`xs`–`xxxl`):** Customize thresholds via `screenXS`–`screenXXXL` (`5.1.0+`); remember responsive `flex` (`5.14.0+`) requires CSS Variables and `xxxl` (`>=1920px`) was added in `6.3.0`.

## Verification Checklist

- [ ] Scales cleanly across `1280`, `1366`, `1440`, and `1920px` with zero horizontal overflow.
- [ ] Left-Right pins nav (`208`/`272`/`64px`); Top-Bottom honors minimum outer margins.
- [ ] `Row`/`Col` obey strict nesting, fixed even gutters, and `1–4` horizontal boxes.
- [ ] Breakpoint overrides match `xs <576`, `sm >=576`, `md >=768`, `lg >=992`, `xl >=1200`, `xxl >=1600`, `xxxl >=1920`.
- [ ] Panel widths draw from Array A (`[4..1920]`) and Array B (`[8..1440]`).
