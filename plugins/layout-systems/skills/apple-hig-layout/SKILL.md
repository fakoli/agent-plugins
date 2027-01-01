---
name: apple-hig-layout
description: Apply Apple Human Interface Guidelines layout, spatial layout, and RTL principles across iOS, iPadOS, macOS, tvOS, visionOS, and watchOS. Covers visual hierarchy, Liquid Glass chrome, size classes, Dynamic Type adaptability, layout guides, safe areas, tvOS 2–9 column grids, visionOS FOV/depth/angular scale, watchOS control limits, and RTL mirroring.
---

# Apple HIG Layout

Design layouts that feel native across Apple display sizes, orientations, multitasking states, spatial environments, and RTL locales by pairing clear hierarchy with size-class adaptability, safe-area discipline, and platform-authentic chrome.

## Spatial Thesis

Before changing layout code, state:
1. **Reading & priority order:** What anchors top-leading (auto-mirroring for RTL) and what subordinates via alignment and indentation.
2. **Chrome vs. content separation:** Where content runs full-bleed beneath Liquid Glass / scroll-edge controls vs. stays inset inside safe areas.
3. **Size-class map:** Behavior across all 4 iOS/iPadOS `(horizontal, vertical)` pairs (`compact`/`regular` × `compact`/`regular`), never device names or orientations.
4. **Dynamic Type, spatial & RTL extremes:** Horizontal→vertical reflow, visionOS FOV/depth/angular scale, and RTL paragraph/numeral/icon mirroring rules.

## Token-Efficient Lookup

Resolve `<plugin-root>` as `../..` from this skill folder:

```bash
python3 "<plugin-root>/scripts/layout_ref.py" index --system apple-hig
python3 "<plugin-root>/scripts/layout_ref.py" get apple-hig:visionos-spatial-fov-depth-scale
python3 "<plugin-root>/scripts/layout_ref.py" doc apple-hig/right-to-left
python3 "<plugin-root>/scripts/layout_ref.py" tokens apple-hig --section visionos
```

*Shell unavailable fallback:* Read `data/tokens.json` or the routed `references/<topic>.md` file directly from this skill directory.

## Component Routing Table (10 Atomic Offline Docs)

| Component / Topic | Entry IDs | Offline Reference |
|---|---|---|
| Visual hierarchy, reading order, grouping, progressive disclosure | `apple-hig:visual-hierarchy` | [references/visual-hierarchy.md](references/visual-hierarchy.md) |
| Liquid Glass, scroll-edge effect, `backgroundExtensionEffect()` | `apple-hig:liquid-glass-chrome` | [references/liquid-glass-and-chrome.md](references/liquid-glass-and-chrome.md) |
| iOS/iPadOS 4 size-class combinations & multitasking | `apple-hig:size-classes` | [references/size-classes.md](references/size-classes.md) |
| Dynamic Type reflow, locked-app resize, Unity plug-in, artwork scaling | `apple-hig:dynamic-type-adaptability` | [references/dynamic-type-and-adaptability.md](references/dynamic-type-and-adaptability.md) |
| Layout guides (`UILayoutGuide`/`NSLayoutGuide`) & safe areas | `apple-hig:guides-safe-areas` | [references/guides-and-safe-areas.md](references/guides-and-safe-areas.md) |
| macOS bottom-edge avoidance & camera housing clearance | `apple-hig:macos-window-safety` | [references/macos-layout.md](references/macos-layout.md) |
| tvOS 60/80pt overscan, titled rows & 2–9 column grids | `apple-hig:tvos-safe-zone-grids` | [references/tvos-grids-and-safe-zone.md](references/tvos-grids-and-safe-zone.md) |
| visionOS windows, ornaments, 30°/60°/90° FOV, depth & angular scale | `apple-hig:visionos-windows-ornaments`, `apple-hig:visionos-spatial-fov-depth-scale` | [references/visionos-spatial-layout.md](references/visionos-spatial-layout.md) |
| watchOS button caps (≤3 glyph / ≤2 text) & autorotation | `apple-hig:watchos-compact-layout` | [references/watchos-layout.md](references/watchos-layout.md) |
| RTL text/numeral rules, +~2pt boost & mirroring matrix | `apple-hig:rtl-text-and-numbers`, `apple-hig:rtl-controls-images-icons` | [references/right-to-left.md](references/right-to-left.md) |

## Core Guardrails (Apple HIG Floor)

- **Size classes over idiom/orientation:** Branch on `horizontalSizeClass` and `verticalSizeClass`, keeping functionality invariant across resizes.
- **Floating Liquid Glass chrome:** Extend media edge-to-edge under bars; use scroll-edge effects and `backgroundExtensionEffect()` instead of opaque slabs.
- **Hardware & platform safety:** Honor `SafeAreaRegions`, macOS top toolbar placement, tvOS `60/80pt` overscan + `40pt`/`≥100pt` focus padding + dual titled-row clearance, and watchOS `≤3` glyph / `≤2` text (non-scrolling) buttons.
- **visionOS ergonomics:** Never head-anchor content; keep button centers **≥60 pt apart** with **≥16 pt clear space** and zero overlap; avoid depth on text; use angular points + dynamic scale by default; prefer indirect gestures.
- **RTL precision:** Align 1–2 line UI blocks to context and `≥3`-line paragraphs to their own language; never reverse literal digits; boost Arabic/Hebrew ~2 pt beside ALL-CAPS Latin; keep negation backslashes and right-handed tools unflipped.

## Verification Checklist

- [ ] Primary content anchors top-leading and adapts across all 4 size classes without losing features.
- [ ] Large Dynamic Type sizes wrap/stack without clipping; full-bleed backgrounds preserve aspect ratio.
- [ ] Controls stay strictly inside safe areas; Liquid Glass bars float cleanly over content.
- [ ] Platform specs hold (macOS, tvOS 2–9 col + titled-row gaps, visionOS FOV/depth/60pt+16pt, watchOS caps).
- [ ] RTL checks pass (3-line rule, uniform mixed lists, literal digits, SF Symbols, unflipped logos/photos/slashes/tools).
