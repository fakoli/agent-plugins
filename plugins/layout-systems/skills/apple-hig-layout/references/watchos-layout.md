---
id: apple-hig:watchos-compact-layout
system: apple-hig
topic: watchos-layout
spec_version: "Apple HIG Layout (updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/layout#watchOS
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — watchOS Compact Layout

Design for glanceable, constrained watch displays with strict horizontal control caps and wrist-flip ergonomics.

## 1. Side-by-Side Control Limits
- **Glyph buttons:** Maximum **3 buttons** side by side in a single row.
- **Text buttons:** Maximum **2 short-label buttons** side by side — **and only when the screen does not scroll**.
- **Default preference:** Prefer **full-width stacked text buttons** so labels stay legible without truncation.

## 2. Autorotation for Shareable Views
- Normally, flipping the wrist away sleeps the watch display.
- Enable **`WKExtension.isAutorotating`** for views wearers intentionally tilt outward to show others — e.g., **photos/images or QR codes**.

## Model-Failure Traps
- Placing 4+ icon buttons or 3 text buttons in one watchOS row creates cramped, untappable controls.
- Putting 2 side-by-side text buttons on a scrolling watchOS screen violates HIG guidance; stack them full-width instead.

## Example (SwiftUI)
```swift
// Non-scrolling screen: max 2 short-label text buttons side by side
HStack(spacing: 8) {
    Button("Cancel", role: .cancel) {}
    Button("Start") {}
        .buttonStyle(.borderedProminent)
}
```
