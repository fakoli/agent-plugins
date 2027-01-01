---
id: apple-hig:dynamic-type-adaptability
system: apple-hig
topic: dynamic-type-adaptability
spec_version: "Apple HIG Layout (updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/layout#Adaptability
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — Dynamic Type & Adaptability

Layouts must respond gracefully across screen sizes, orientations, aspect ratios, Dynamic Island, Display Zoom, external displays, resizable windows, Dynamic Type sizes, and locale variations (LTR/RTL, text expansion, date/time/number formatting, font variations).

## 1. Orientation-Locked Apps Still Must Resize
Even if an app or game locks orientation (e.g., a landscape-only game), it **must still resize gracefully** across different devices, aspect ratios, and window configurations.

## 2. Dynamic Type Layout Reflow
People increase system text size via **Dynamic Type** for readability. Fixed layouts break completely for those users. When text enlarges:
- **Reflow horizontal pairs vertically:** Switch side-by-side `HStack` label/value pairs into vertical `VStack` stacks to preserve horizontal space.
- **Allow containers & table rows to grow vertically:** Never clip or overlap enlarged text.
- **Allow single-line rows to wrap multi-line:** Expand height dynamically to fit wrapped lines.
- **Unity games:** Use Apple's **`Apple.Accessibility`** Unity plug-in (`github.com/apple/unityplugins`) to support Dynamic Type inside Unity-based games.

## 3. Background Artwork Scaling
- Windows can be **very wide and short** or **tall and narrow**.
- **Never distort aspect ratio** (no stretching, letterboxing, or pillarboxing).
- **Scale proportionally to fill** the full screen/window (`scaledToFill`), and design background artwork with extra bleed margin beyond standard aspect ratios.

## 4. Preview & Testing Strategy
- Streamline QA by testing the **smallest and largest layouts first** across size classes, localizations, and text sizes.
- Use Xcode **Device Hub** to catch clipping and layout defects during **iPad window resizing** and **iPhone Mirroring on Mac** (where users freely resize width and height).

## Example (SwiftUI)
```swift
struct MetricRow: View {
    @Environment(\.dynamicTypeSize) private var typeSize
    let label: String
    let value: String

    var body: some View {
        let layout = typeSize.isAccessibilitySize
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 4))
            : AnyLayout(HStackLayout(alignment: .firstTextBaseline))
        layout {
            Text(label).font(.body)
            if !typeSize.isAccessibilitySize { Spacer() }
            Text(value).font(.body.monospacedDigit()).foregroundStyle(.secondary)
        }
    }
}
```
