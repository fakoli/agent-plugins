---
id: apple-hig:liquid-glass-chrome
system: apple-hig
topic: liquid-glass-chrome
spec_version: "Apple HIG Layout (Liquid Glass added 2025-06-09; updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/layout#Visual-hierarchy
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — Liquid Glass & Chrome Differentiation

Separate floating interactive controls from scrolling and full-bleed content without slicing screens apart with solid opaque bars.

## 1. Liquid Glass & Scroll Edge Effects
- On all Apple platforms that support **Liquid Glass**, adopt it so interactive controls share a distinct, system-native appearance elevated above underlying content.
- **Avoid solid or semi-opaque color slabs** directly beneath toolbars, navigation bars, or tab bars.
- Use a **scroll edge effect** to visually separate and elevate floating controls over scrolling content (see HIG *Scroll views*).

## 2. Full-Bleed Backgrounds Under Chrome
- Extend full-screen background content **underneath sidebars, toolbars, and tab bars** so it fills the entire screen or window edge-to-edge.
- Keep **foreground text and interactive controls** strictly inside the safe area (only background artwork extends under bars).

## 3. Background Extension Effect
When scaling a full-bleed image to the full window edge causes a **sidebar or inspector** to cover important subject matter:
- Apply **`backgroundExtensionEffect()`** (SwiftUI) or **`UIBackgroundExtensionView`** (UIKit).
- The system **flips (mirrors) and blurs** the image seamlessly underneath the adjacent sidebar/inspector so the artwork appears continuous edge-to-edge while keeping the focal subject unobstructed in the content pane.

## Do / Don't
- **Do:** Let scrolled content blur/pass beneath floating Liquid Glass bars with a scroll edge effect.
- **Do:** Use `backgroundExtensionEffect()` when a leading sidebar would crop a hero photo on iPad/Mac.
- **Don't:** Add hand-rolled opaque background strips behind navigation bars or stretch image aspect ratios to avoid sidebar overlap.

## Example (SwiftUI)
```swift
NavigationSplitView {
    SidebarList()
} detail: {
    ScrollView {
        Image("HeroLandscape")
            .resizable()
            .scaledToFill()
            .backgroundExtensionEffect()
        ArticleBody()
            .padding()
    }
    .ignoresSafeArea(edges: .top)
}
```
