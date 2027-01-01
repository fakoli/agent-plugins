---
id: material-3:bidirectionality-rtl
system: material-3
topic: bidirectionality-rtl
spec_version: "Material Design 3 Layout (2026)"
source_url: https://m3.material.io/foundations/layout/bidirectionality-rtl
retrieved_at: 2026-12-31
status: active
---

# Material Design 3 — Bidirectionality & RTL

Supports 2B+ RTL readers (**Arabic, Hebrew, Farsi/Persian, Urdu**). Material uses logical **`leading`** and **`trailing`** tokens, with explicit exceptions that stay LTR.

## 1. Mirroring & Mandatory Non-Mirroring Exceptions
Reading flow starts **top-right**; layout alignment, canonical layouts (e.g., Supporting Pane sits on the **left**), and horizontal order mirror.

| Category | Direction in RTL | Rule |
|---|---|---|
| Canonical layouts (Feed, List-Detail, Supporting Pane) | **Mirror** | Leading pane moves to the right |
| Media players (video/audio controls & progress) | **Always LTR** | Even in Urdu, media progress/controls stay LTR |
| Circular time, clock icons, circular refresh, circular progress | **Never mirror** | Always rotate **clockwise** |
| **Hebrew** timelines, media controls & linear progress | **LTR exception** | Other RTL scripts fill linear progress R→L |
| **Persian & Urdu** graphs & charts | **LTR exception** | Do not mirror plotted axes/series |
| Directional icons (back, forward, send) | **Mirror** | Flip horizontal direction |
| Help icon (`?`) | **Language-conditional** | Mirrors in **Urdu & Persian**, not all RTL scripts |
| 12h / 24h clocks | **Clockwise** | Surrounding buttons mirror; 12h **AM/PM moves left** |

## 2. Two-Part Text Rendering
Require **both** RTL **alignment** (box edge) AND RTL **directionality** (in-box flow). Never apply LTR directionality to RTL text (scrambles word order).
- **Email Don't:** Never reverse username and `@domain` (`@google.com` stays to the **right** of the username).
- Audit carefully: text entry, cursor movement, punctuation, phone numbers, URLs, and emails.

## 3. Component & Gesture Mirroring Rules
- **Badges:** Small and large badges move to **top-left** of icons.
- **Toolbars:** Mirror tool order; floating toolbar FAB moves to the **left**.
- **App bars:** Mirror small center-aligned, medium flexible, and large flexible layouts + arrows.
- **Navigation rail / expanded rail:** Always on **leading edge = right side** in RTL.
- **Text fields:** Leading/trailing slots swap (signifier, valid/error, clear, voice, dropdown, image).
- **Chips:** Input chip leading icon/avatar moves right; **trailing icon aligns left**.
- **Swipes & Back:** Mirror horizontal swipes (e.g., delete revealed from **left**) and Android **Predictive Back**.

## Example (CSS Logical Properties)
```css
.m3-badge { position: absolute; inset-block-start: 0; inset-inline-end: 0; }
.m3-media-controls { direction: ltr; } /* always LTR even inside dir="rtl" */
[dir="rtl"] .m3-icon-directional { transform: scaleX(-1); }
```
