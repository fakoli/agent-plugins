---
ids:
  - apple-hig:rtl-text-and-numbers
  - apple-hig:rtl-controls-images-icons
system: apple-hig
topic: right-to-left
spec_version: "Apple HIG Right to Left (all 6 platforms)"
source_url: https://developer.apple.com/design/human-interface-guidelines/right-to-left
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — Right to Left (RTL) Layout & Mirroring

Applies across iOS, iPadOS, macOS, tvOS, visionOS, and watchOS. Prefer standard system components so layouts reverse automatically.

## 1. Text Alignment & Optical Sizing
- **1- and 2-line text blocks:** Align to match the **current interface context** (RTL → right-aligned).
- **Paragraphs (≥ 3 lines):** Align to match the **paragraph's own language**, NOT the UI context (e.g., a 3+ line English paragraph inside an Arabic RTL UI stays **left-aligned**).
- **Mixed-script lists:** Keep **one uniform alignment** matching the interface context across every row — never mix left- and right-aligned rows inside one list.
- **Optical font boost (+~2 pt):** Arabic and Hebrew lack uppercase letters and look smaller next to ALL-CAPS Latin text; increase Arabic/Hebrew size by **about 2 points** beside uppercased Latin labels.

## 2. Numeral Systems & Digit Ordering
- **Hebrew:** Uses **Western Arabic numerals** (`1, 2, 3`).
- **Arabic:** Uses **Western Arabic** or **Eastern Arabic numerals** (`١, ٢, ٣`) depending on country, region, and sub-region. Rely on system number formatting.
- **Literal numbers — NEVER reverse digits:** Specific numbers (`"541"`, `"12345"`, phone numbers, credit card numbers) always stay left-to-right in every script.
- **Directional/counting sequences — reverse *position*, NOT glyphs:** Sliders, progress bars, and `1–5` star ratings run right-to-left (`1` right → `5` left), never mirroring the digit glyphs themselves.

## 3. Mirroring vs. Non-Mirroring Matrix

| Element | Action in RTL | Rule / Exception |
|---|---|---|
| Progress/value controls (sliders, progress bars) | **Flip** | Reverse fill + swap/mirror start/end glyphs (mute right, waves left) |
| Navigation & ordered controls (back, next/prev) | **Flip** | Back points **right** in RTL |
| Literal spatial direction ("to the right") | **Do NOT flip** | Always preserves actual onscreen direction |
| Photos, illustrations, maps, globe artwork | **Do NOT flip** | Alters meaning / risks copyright violation; re-author localized asset if needed |
| Ordered image sets (chronological, alphabetical, favorites) | **Reverse positions only** | Hero moves top-left → top-right; do not mirror individual images |
| Text/reading/motion icons (lists, book spine, sound waves, sidebars) | **Flip** | Use **SF Symbols** for automatic RTL variants |
| Script-bearing icons (`A`, signature `X + line`, rich text, I-beam) | **Localize** | Substitute Hebrew `Alef` / Arabic `Ain` or `Dad`; remove text if unrelated to reading |
| Logos (even with text), universal marks (checkmark) | **Do NOT flip** | User confusion + legal risk |
| Real-world objects & right-handed tools (clocks, controllers, pencils ~45°) | **Do NOT flip** | Preserves natural right-handed recognition |

## 4. Decomposing Complex Custom Icons
- **Negation/prohibition backslashes** (e.g., `speaker.slash.fill`): Flip the base speaker leftward, **keep the backslash unflipped**.
- **Modifier badges** (e.g., `+` on shopping cart): Move badge corner (`top-right` → `top-left`) when flipping the base icon to maintain visual balance.
- **Composite tool + directional base:** Keep right-handed tool angle intact (e.g., magnifying glass slanted ~135° unflipped) while flipping directional content (text lines right-aligned, notification dot top-left).

## Example (SwiftUI)
```swift
HStack(spacing: 8) {
    Image(systemName: "speaker.slash.fill") // speaker flips in RTL; backslash stays intact
    Text("Muted")
        .frame(maxWidth: .infinity, alignment: .leading) // auto-mirrors to right in RTL
}
```
