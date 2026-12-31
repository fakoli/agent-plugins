---
id: fluent-2:spacing-ramp
system: fluent-2
topic: global-spacing-ramp
spec_version: "Fluent 2 Layout"
source_url: https://fluent2.microsoft.design/layout
retrieved_at: 2026-12-31
status: active
---

# Microsoft Fluent 2 — Global Spacing Ramp (4px Base)

Multi-platform ramp mapped natively to platform density and scaling: **iOS `PT`**, **Android `DP`**, **Web React `PX`**. *(Note: the scraped Fluent 2 Layout page does not list a separate Windows unit.)* **Space is measured from an element's bounding box.**

## 1. Complete 17-Token Ramp (`sizeNone`–`size560`)
Naming rule: **token numeric suffix = `value × 10`** (so `size160` = `16`, **NOT** `160px`).

| Token | Value | Role / Note |
|---|---:|---|
| `sizeNone` | `0` | Flush |
| `size20` | `2` | **Icon alignment exception** (aligns Fluent icon padding to 4px grid) |
| `size40` | `4` | 1× base unit |
| `size60` | `6` | **Icon alignment exception** |
| `size80` | `8` | 2× base unit |
| `size100` | `10` | **Icon alignment exception** |
| `size120` | `12` | 3× base unit |
| `size160` | `16` | 4× base unit |
| `size200` | `20` | 5× base unit |
| `size240` | `24` | 6× base unit |
| `size280` | `28` | 7× base unit |
| `size320` | `32` | 8× base unit |
| `size360` | `36` | 9× base unit |
| `size400` | `40` | 10× base unit |
| `size480` | `48` | 12× base unit *(jumps past omitted `44`!)* |
| `size520` | `52` | 13× base unit |
| `size560` | `56` | 14× base unit |

## 2. Four Application Tiers & Touch Targets
1. **Component spacing:** Small internal spacers keeping parts tied yet perceivable and distinct.
2. **Pattern spacing:** Consistent cross-product rhythm so users jump in quickly.
3. **Layout spacing:** Directs the eye to high-importance areas and what comes next.
4. **Responsive spacing:** Adjusts spacing inside **components, patterns, AND layouts** (all three tiers) for device scale.

- **Touch targets protected by spacers:** **iOS & Web `44 × 44`**, **Android `48 × 48`**.

## Model-Failure Traps
- **`size440` (`44`) does NOT exist** — the ramp jumps from `size400` (`40`) straight to `size480` (`48`) even though iOS/Web touch target is `44×44`. Also avoid hallucinating `size140`, `size180`, `size600`, or `size16`.
- Do not use `2`, `6`, or `10` as general-purpose spacing tokens — they exist solely to compensate for extra padding inside Fluent icons.

## Example (Complete 17-Token CSS)
```css
:root {
  --f2-size-none: 0px;
  --f2-size-20: 2px;   --f2-size-40: 4px;   --f2-size-60: 6px;   --f2-size-80: 8px;
  --f2-size-100: 10px; --f2-size-120: 12px; --f2-size-160: 16px; --f2-size-200: 20px;
  --f2-size-240: 24px; --f2-size-280: 28px; --f2-size-320: 32px; --f2-size-360: 36px;
  --f2-size-400: 40px; /* note: no size440 */ --f2-size-480: 48px;
  --f2-size-520: 52px; --f2-size-560: 56px;
}
```
