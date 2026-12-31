---
id: apple-hig:macos-window-safety
system: apple-hig
topic: macos-layout
spec_version: "Apple HIG Layout (updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/layout#macOS
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — macOS Window Layout

macOS apps run inside freely movable, resizable windows on displays that may include a top camera housing.

## 1. Bottom-Edge Avoidance
- **Avoid placing controls or critical information at the bottom edge of a window.**
- People frequently drag macOS windows downward so the bottom edge extends **below the bottom of the screen**.
- Anchor primary commands in the **window toolbar** (top) or leading/trailing **sidebars/inspectors** rather than bottom action footers.

## 2. Top Camera Housing Clearance
- **Avoid displaying content behind the camera housing** at the top edge of the display (especially in full-screen or borderless windows).
- Configure **`NSPrefersDisplaySafeAreaCompatibilityMode`** in `Info.plist` when compatibility-mode safe area framing is required.

## Model-Failure Traps
- Porting an iOS bottom tab bar or critical Save/Confirm bar directly to the bottom edge of a resizable macOS window risks hiding primary actions offscreen.

## Example (SwiftUI)
```swift
NavigationSplitView {
    Sidebar()
} detail: {
    EditorCanvas()
        .toolbar {
            ToolbarItemGroup(placement: .primaryAction) {
                Button("Export", systemImage: "square.and.arrow.up", action: exportDoc)
            }
        }
}
.frame(minWidth: 720, minHeight: 480)
```
