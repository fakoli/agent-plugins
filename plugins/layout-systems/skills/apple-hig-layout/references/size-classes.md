---
id: apple-hig:size-classes
system: apple-hig
topic: size-classes
spec_version: "Apple HIG Layout (updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/layout#Size-classes
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — Size Classes (iOS & iPadOS)

Size classes describe **how much horizontal and vertical space is actually available** to an iOS or iPadOS app interface — independent of physical device model or screen orientation.

## 1. The Four Combinations

| Horizontal | Vertical | Shape | Typical Contexts | Typical Chrome Adaptation |
|---|---|---|---|---|
| `compact` | `compact` | Narrow & short | Quarter-screen iPad window, compact landscape phone | Single-column focus; minimize vertical bar height |
| `compact` | `regular` | Narrow & tall | iPhone portrait, iPad Slide Over, narrow Split View, iPhone Mirroring default | Bottom tab bar + navigation stack |
| `regular` | `compact` | Wide & short | Large iPhone landscape, wide short iPad multitasking window | Side-by-side layout; restrained vertical chrome |
| `regular` | `regular` | Wide & tall | Full-screen iPad, large iPad multitasking window, resized iPad app on macOS | Sidebar (`NavigationSplitView`) + visible inline toolbar actions |

*(Scope note: Apple HIG defines `compact`/`regular` size classes for **iOS and iPadOS** apps — including when freely resized in iPadOS multitasking, running on macOS, or displayed via **iPhone Mirroring on Mac**.)*

## 2. Core Rules
1. **Branch on size classes, never device type (`idiom`) or orientation.** Orientation and device type do not tell you how much window space is actually available.
2. **Design for all 4 combinations.** Do not assume `regular` width always implies `regular` height (or vice versa): a layout built solely for `R×C` wastes vertical height when resized to `R×R`.
3. **Keep functionality invariant.** Changing size classes adjusts **how much functionality is visible onscreen** (e.g., promoting a **tab bar → sidebar**, or surfacing overflow-menu commands inline), never removing capabilities.
4. **Keep idiom recognizable.** Even when a window resizes across size classes, its device **idiom** (the platform it was built for) stays the same — keep patterns familiar to that platform.

## 3. APIs & Model-Failure Traps
- **SwiftUI:** `@Environment(\.horizontalSizeClass)` and `@Environment(\.verticalSizeClass)` (`UserInterfaceSizeClass`).
- **UIKit:** `UITraitChangeObservable`.
- **Trap:** Checking `UIDevice.current.userInterfaceIdiom == .pad` breaks in iPad Split View, Slide Over, Stage Manager, and resized macOS/iPhone Mirroring windows.

## Example (SwiftUI)
```swift
struct AdaptiveShell: View {
    @Environment(\.horizontalSizeClass) private var hSize
    @Environment(\.verticalSizeClass) private var vSize

    var body: some View {
        if hSize == .regular {
            NavigationSplitView { SidebarView() } detail: {
                DetailView(isShort: vSize == .compact)
            }
        } else {
            TabView { PrimaryTab(); SecondaryTab() }
        }
    }
}
```
