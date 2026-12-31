---
id: ant-design:unified-canvas
system: ant-design
topic: unified-canvas-and-resolutions
spec_version: "Ant Design Layout Spec"
source_url: https://ant.design/docs/spec/layout
retrieved_at: 2026-12-31
status: active
---

# Ant Design — Unified Canvas & Target Resolutions

Inspired by Le Corbusier's architectural ethic — **"beauty of order"** — Ant Design treats UI layout space as dynamic and systematic rather than static print graphic design.

## 1. Unified Design Board
- Standardize desktop design boards at **`1440 px`** width across the organization to minimize design-engineering communication cost.
- Reference top header height: **`64 px`**.
- Reference Top-Bottom content area width on `1440 px`: **`1168 px`** (divided across 24 elastic columns).

## 2. Mainstream Desktop Resolution Envelope
Plan and validate adaptation explicitly across:
- **`1920 px`** (wide ceiling)
- **`1440 px`** (canonical unified design board)
- **`1366 px`** (mainstream laptop)
- **`1280 px`** (dense enterprise floor)

Combine front-end, plane-composition, and interaction perspectives when deciding which blocks stay fixed and which scale dynamically.

## Example (CSS Constants)
```css
:root {
  --ant-board-width: 1440px;
  --ant-header-height: 64px;
  --ant-content-max: 1168px;
}
.ant-shell-min { min-width: 1280px; }
```
