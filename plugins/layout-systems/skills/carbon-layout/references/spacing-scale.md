---
id: carbon:spacing-scale
system: carbon
topic: spacing-scale
spec_version: "IBM Carbon Spacing Overview"
source_url: https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview
retrieved_at: 2026-12-31
status: active
---

# IBM Carbon — Spacing Scale, Non-Token Methods & FAQ

The Carbon spacing scale complements the 2x Grid and type scale using multiples of **2, 4, and 8** for both component internals and layout density.

## 1. Complete 13-Step Scale (`$spacing-01`–`$spacing-13`)

| Token | rem | px | Notes |
|---|---:|---:|---|
| `$spacing-01` | `0.125` | `2` | Micro hairline |
| `$spacing-02` | `0.25` | `4` | Tight icon/label gap |
| `$spacing-03` | `0.5` | `8` | 1 mini unit |
| `$spacing-04` | `0.75` | `12` | *Not in 2x Grid fixed sizing scale* |
| `$spacing-05` | `1` | `16` | Default box padding / paragraph |
| `$spacing-06` | `1.5` | `24` | Component group gap |
| `$spacing-07` | `2` | `32` | Standard 2x Grid gutter |
| `$spacing-08` | `2.5` | `40` | *Not in 2x Grid fixed sizing scale* |
| `$spacing-09` | `3` | `48` | Major section spacing |
| `$spacing-10` | `4` | `64` | Page breathing room |
| `$spacing-11` | `5` | `80` | Large divider |
| `$spacing-12` | `6` | `96` | Hero / section break |
| `$spacing-13` | `10` | `160` | **+64 px jump** from `$spacing-12` |

*(No `$spacing-00` exists — use bare `0` for zero edges.)*

## 2. All 7 Approved Sass Shorthand Examples
```scss
margin: $spacing-03;
margin: $spacing-03 $spacing-01;
margin: $spacing-07 0 $spacing-04 0;
margin-right: $spacing-05;
padding: $spacing-04;
padding: $spacing-05 $spacing-03;
padding: $spacing-07 $spacing-04 0 $spacing-04;
```

## 3. Non-Token Options & Percentages
- **`center`:** Fluidly center an element between two edges.
- **`auto`:** Asymmetrical fluid spacing on one side.
- **`gutter`:** Space items between grid columns. *(Upstream typo note: Spacing Overview's table says "12 columns" — a legacy carryover; the authoritative 2x Grid uses **4 / 8 / 16 columns**.)*
- **Percentages:** `50%` (1/2) or `33%` (1/3) divide pages **and control `min-width` / `max-width`**.

## 4. FAQ Rulings & Model-Failure Traps
- **Off-scale exceptions:** Rare exceptions exist, *but deviating from the scale should be avoided whenever possible*.
- **Horizontal grid spacing:** *"Can I still use the Carbon grid for horizontal spacing? **Yes, in fact it’s encouraged.**"*
- **Static tokens + breakpoint stepping:** Tokens never auto-scale — jump steps explicitly at breakpoints (e.g., `1440px`: `padding-right: $spacing-05` → `768px`: `padding-right: $spacing-03`).
- **Trap:** Never hallucinate `6px`, `20px`, `28px`, `56px`, `72px`, `128px`, `$spacing-00`, or `$spacing-14`.
