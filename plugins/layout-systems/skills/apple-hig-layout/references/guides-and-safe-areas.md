---
id: apple-hig:guides-safe-areas
system: apple-hig
topic: guides-and-safe-areas
spec_version: "Apple HIG Layout (updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/layout#Guides-and-safe-areas
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — Layout Guides & Safe Areas

Layout guides and safe areas keep content aligned, readable, and unobstructed by hardware features or system chrome without brittle pixel offsets.

## 1. Layout Guides (`UILayoutGuide` / `NSLayoutGuide`)
A **layout guide** is a non-rendering rectangular region used to position, align, and space content cleanly without polluting the view hierarchy with invisible spacer views.
- **Standard margins:** Apply consistent outer padding via predefined system margin guides (`layoutMarginsGuide`).
- **Readable content width:** Restrict text line length on wide screens for optimal readability (`readableContentGuide`).
- **Custom layout guides:** Define reusable geometric anchors when multiple elements share complex alignment or spacing.

## 2. Safe Areas (`SafeAreaRegions`)
A **safe area** is the window region not obscured on any edge by:
- **Hardware features:** Dynamic Island, rounded display corners, home indicator, Mac camera housing.
- **System or app views:** Status bar, navigation bar, toolbar, tab bar.

### Placement Rules
- **Essential content & interactive controls** MUST stay inside the safe area.
- **Full-bleed backgrounds & decorative media** may ignore safe areas (`.ignoresSafeArea()`) so they flow cleanly underneath translucent or Liquid Glass bars.
- Use **`.safeAreaInset(edge:)`** for persistent custom floating bars so scroll containers automatically adjust their scrollable content insets.

## Model-Failure Traps
- Calling `.ignoresSafeArea()` on a root view containing buttons or text pushes interactive targets behind the Dynamic Island or home indicator.
- Hardcoding top/bottom pixel offsets (`padding(.top, 59)`) breaks immediately across device models and multitasking windows.

## Example (SwiftUI)
```swift
ZStack {
    Color(.systemGroupedBackground).ignoresSafeArea()
    ScrollView {
        VStack(alignment: .leading, spacing: 16) { ContentBlocks() }
            .padding(.horizontal)
            .frame(maxWidth: 680)
            .frame(maxWidth: .infinity)
    }
    .safeAreaInset(edge: .bottom) {
        PrimaryActionBar().padding(.horizontal)
    }
}
```
