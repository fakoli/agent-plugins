---
id: apple-hig:tvos-safe-zone-grids
system: apple-hig
topic: tvos-grids-and-safe-zone
spec_version: "Apple HIG Layout (updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/layout#tvOS
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — tvOS Safe Zone & 2–9 Column Grids

tvOS interfaces operate at 10-foot viewing distance with TV overscan cropping and focus-scaling selection effects.

## 1. Overscan Safe Area
- Inset all primary content:
  - **Top & bottom:** `60 pt`
  - **Left & right (sides):** `80 pt`
- Protects content from TV compatibility settings and overscan cropping.

## 2. Focus Padding & Spacing Consistency
- In UIKit / focus APIs, **an element grows larger when focused**.
- Leave sufficient padding between unfocused rows and columns so focused items never overlap neighbors or headings.
- **Maintain consistent spacing:** Inconsistent gaps break grid perception and hurt scannability.
- **Symmetrical offscreen peeks:** Keep partially visible offscreen content the **same width on both left and right edges** to keep attention centered on fully visible items.

## 3. Titled-Row Vertical Clearance Anatomy
When a shelf row includes a heading title, provide explicit breathing room in **both** places:
1. Between the **bottom of the previous unfocused row** and the **center of the title**.
2. Between the **bottom of the title** and the **top of the unfocused items** in the row.

## 4. Official 2–9 Column Grid Table (`UICollectionViewFlowLayout`)

| Columns | Unfocused Content Width | Horizontal Spacing | Min Vertical Spacing |
|---:|---:|---:|---:|
| 2 | `860 pt` | `40 pt` | `100 pt` |
| 3 | `560 pt` | `40 pt` | `100 pt` |
| 4 | `410 pt` | `40 pt` | `100 pt` |
| 5 | `320 pt` | `40 pt` | `100 pt` |
| 6 | `260 pt` | `40 pt` | `100 pt` |
| 7 | `217 pt` | `40 pt` | `100 pt` |
| 8 | `184 pt` | `40 pt` | `100 pt` |
| 9 | `160 pt` | `40 pt` | `100 pt` |

## Example (SwiftUI)
```swift
let columns = Array(repeating: GridItem(.fixed(410), spacing: 40), count: 4)
ScrollView {
    LazyVGrid(columns: columns, spacing: 100) {
        ForEach(items) { item in MediaCard(item: item) }
    }
    .padding(.vertical, 60)
    .padding(.horizontal, 80)
}
```
