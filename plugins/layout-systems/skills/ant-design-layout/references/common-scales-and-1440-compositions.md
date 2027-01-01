---
id: ant-design:common-scales
system: ant-design
topic: common-scales-and-1440-compositions
spec_version: "Ant Design Layout Spec"
source_url: https://ant.design/docs/spec/layout
retrieved_at: 2026-12-31
status: active
---

# Ant Design — Two 8-Fold Common Scale Arrays & 1440px Compositions

Extracted across AntFin enterprise products to deliver consistent spatial rhythm and balanced proportions.

## 1. The Two 8-Fold Golden-Ratio Arrays
- **Array A (Blue, ceiling `1920 px`):** `4, 16, 24, 40, 64, 104, 168, 272, 440, 720, 1152, 1920`
- **Array B (Red, ceiling `1440 px`):** `8, 12, 20, 32, 48, 80, 128, 208, 336, 552, 896, 1440`

## 2. Nine Verified 1440px Compositions (with `64 px` Top Header)

| Archetype | Segments (px, sum = `1440`) | Best For |
|---|---|---|
| Icon rail + sub-nav + main | `64 + 16 + 64 + 128 + 1152 + 16` | Multi-app suite with narrow tool strip |
| Classic sidebar + main | `208 + 48 + 16 + 1152 + 16` | Standard enterprise console |
| Symmetric 3-column | `272 + 896 + 272` | Balanced workspace with dual panels |
| Sidebar + canvas + inspector | `208 + 720 + 48 + 24 + 440` | Editor / triage console with right drawer |
| Top-bottom centered (`1152`) | `16 + 128 + 1152 + 128 + 16` | Docs / portal overview |
| Dual sidebars + center (`896`) | `208 + 48 + 16 + 896 + 16 + 48 + 208` | Studio / IDE-like shell |
| Wide sidebar + main (`1152`) | `272 + 1152 + 16` | Deep tree nav + wide tables |
| Top-bottom wide (`1200`) | `16 + 104 + 1200 + 104 + 16` | Wide dashboard without sidebar |
| Dual nested left + main + inspector | `168 + 168 + 720 + 48 + 64 + 272` | 2-level category browser + detail + inspector |

## 3. Inspiration, Not Limitation
Permuting Array A/B numbers alone does not guarantee good design — always weigh usability, scan order, and task efficiency alongside rhythmic proportions.

## Example (CSS `208 + 720 + 48/24 + 440` Workbench)
```css
.ant-workbench-body {
  display: grid;
  grid-template-columns: 208px minmax(0, 1fr) 440px;
  column-gap: 24px;
  padding-inline-end: 24px;
}
```
