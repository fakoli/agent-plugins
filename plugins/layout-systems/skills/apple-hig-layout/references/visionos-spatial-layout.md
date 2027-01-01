---
ids:
  - apple-hig:visionos-windows-ornaments
  - apple-hig:visionos-spatial-fov-depth-scale
system: apple-hig
topic: visionos-spatial-layout
spec_version: "Apple HIG Layout & Spatial Layout (updated 2026-09-09)"
source_url: https://developer.apple.com/design/human-interface-guidelines/spatial-layout
retrieved_at: 2026-12-31
status: active
---

# Apple HIG — visionOS Windows, Ornaments & Spatial Layout

Consolidates Apple HIG **Layout > visionOS** and **Spatial layout** guidance for windows, RealityKit volumes, and immersive spaces.

## 1. Containers, Resizing & Ornaments
- **Three containers:** `window` (2D + optional sparse inset 3D), **volume** (bounded 3D via **RealityKit**, rendered **without a visible frame**), or **immersive space**.
- **Support resizing:** Use min/max limits to prevent overlap or unwieldy sprawl — never to block resizing. At very large widths, **horizontally center** content. *(Example: Safari lets users resize the browser window while capping its custom navigation-bar ornament to a fixed maximum size.)*
- **Limit open windows:** Too many windows obscure surroundings, feel overwhelming, and make relocating apps cumbersome.
- **Inline 3D sparingly:** Inset 3D models inside 2D windows so they cannot clip window edges; move 3D-first content to a volume or immersive space.
- **Ornaments vs. adjacent windows:** Reserve ornaments for app-specific interactive controls (toolbars, playback). Open supplemental content in an **adjacent window** via `defaultWindowPlacement(_:)`.

## 2. Field of View (FOV), Posture & Spatial Anchoring
- FOV (visible space without moving the head) varies per wearer by **Light Seal** and **peripheral acuity**.
- Official HIG FOV diagram maps concentric **30°, 60°, and 90° zones** centered on the app window.
- **Launch & posture centering:** Open apps directly ahead in FOV. Upright → eye line perpendicular to window center. **Reclining → place a short distance away, raised and tilted toward the wearer.**
- **Peripheral restraint:** Keep key content centered; avoid distracting motion or bright high-contrast elements in the periphery.
- **Never head-anchor ("head-lock") content:** Static head-locking feels stuck, confined, and uncomfortable — especially when obscuring passthrough. **Anchor content in space.**
- **Recentering:** Pressing the **Digital Crown** recenters content automatically (no custom app code required).

## 3. Depth & Eye-Refocus Fatigue
- Humans judge depth via **distance, occlusion, and shadow**; Vision Pro automatically updates **color temperature, reflections, and shadow** dynamically. SwiftUI adds subtle depth to 2D windows automatically.
- **Conflict warning:** Missing or physically conflicting depth cues cause visual discomfort.
- **Z-axis hierarchy:** When a **sheet** opens over a window, **the parent window recedes along the z-axis**.
- **Do NOT add depth to text** (harms readability, slows scanning, causes discomfort).
- **Selective depth:** Separate **large elements** (e.g., tab bar/toolbar from window), not small elements (lifting a button's symbol harms legibility). Limit depth planes and transition speed — **eyes must refocus for each depth difference**, causing fatigue.

## 4. Angular Points & Scale Modes
- **visionOS point = angular unit** (unlike 2D platforms where points map to resolution-dependent pixels).

| Scale Mode | Behavior | When to Use |
|---|---|---|
| **Dynamic scale** *(default)* | Scales physical size with distance so perceived angular size, legibility, and usability stay constant | Interactive windows and standard UI |
| **Fixed scale** | Constant physical dimensions (appears smaller farther along z-axis) | Sparingly — noninteractive life-size physical previews only |

## 5. Interactive Ergonomics, Gestures & Immersion
- **Button spacing (March 29, 2024 update):** Regular buttons need **centers ≥ 60 pt apart** AND **≥ 16 pt clear space** between them. **Never overlap interactive controls with other controls or views.**
- **Indirect vs. direct gestures:** Prioritize **indirect gestures** (any distance, hands down outside FOV). Reserve **direct finger-touch gestures** (tiring at/above eye level) for brief close inspection of nearby objects.
- **Stationary usability:** Support full use with minimal or no physical movement unless essential.
- **Floor alignment:** For large immersive scenes rising from the floor, place content on a **flat horizontal plane aligned with the floor**.

## Example (SwiftUI)
```swift
ContentView()
    .ornament(attachmentAnchor: .scene(.bottom)) {
        HStack(spacing: 24) { // centers >=60pt, clear gap >=16pt
            PlayButton()
            ShareButton()
        }
        .padding(.horizontal, 20).padding(.vertical, 12)
        .glassBackgroundEffect()
    }
```
