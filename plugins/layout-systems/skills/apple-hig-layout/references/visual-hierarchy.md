---
id: apple-hig:visual-hierarchy
system: apple-hig
topic: visual-hierarchy
spec_version: "Apple HIG Layout (updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/layout#Visual-hierarchy
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — Visual Hierarchy

Structure screens so users immediately grasp priority, relationships, and available actions from the moment an app opens.

## 1. Reading Order & Priority
- Scan order runs **top to bottom** and **leading to trailing**.
- Place the most important content and controls near the **top-leading** edge of the window or display.
- Always use standard system components and **leading/trailing** layout semantics (never hardcoded `left`/`right`) so right-to-left (RTL) locales mirror automatically.

## 2. Alignment & Indentation
- **Alignment** makes an interface look neat and organized, helping users track content while scanning or scrolling; aligned items are perceived as **peers**.
- **Indentation** conveys **subordination**: indented items read as children of the heading or row they follow. Never indent elements arbitrarily.

## 3. Grouping Related Items
Choose the lightest grouping mechanism that expresses the relationship cleanly:
1. **Negative space** (implicit proximity — lightest visual weight)
2. **Separator lines** (within lists and tables)
3. **Container shapes** (grouped/inset lists, subtle cards)

## 4. Progressive Disclosure
Showing too much content and too many choices at once slows discovery and comprehension. Defer secondary detail using:
- Disclosure triangles / `DisclosureGroup`
- Pull-down or context menus
- Nested drill-down views
- Horizontally scrollable sections (effective for video, music, and book catalogs)

## 5. Templates & Layout APIs
- Apple provides official templates and layout guides in **Apple Design Resources** for all platforms.
- For custom SwiftUI layout algorithms, use `Composing custom layouts with SwiftUI` (`Layout` protocol).

## Model-Failure Traps
- Hardcoding `leading` as `left` breaks RTL mirroring across every Apple platform.
- Dumping every advanced option inline instead of using disclosure triangles, menus, or nested views increases cognitive load.

## Example (SwiftUI)
```swift
VStack(alignment: .leading, spacing: 16) {
    Text("Project Summary").font(.title2.bold())
    Text("Primary status anchors at top-leading.").font(.body)
    DisclosureGroup("Advanced Settings") {
        VStack(alignment: .leading, spacing: 8) {
            Toggle("Auto-sync", isOn: $autoSync)
            Toggle("Include archives", isOn: $includeArchives)
        }
        .padding(.leading, 12)
    }
}
.padding()
```
