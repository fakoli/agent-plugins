# Design Taste & Visual Style Catalog

Every interactive classroom built with this plugin inherits these shared taste standards, then picks **one** of five visual design styles tailored to the subject matter.

## Non-Negotiable Taste Standards

- **Surface elevation via crisp `1px` borders, not stacked shadows:** Cards use `12px` radius and a single `1px` hairline border. Do not nest cards inside cards inside cards or stack drop shadows.
- **One active accent:** Reserve the single accent color strictly for primary actions, active tabs, slider tracks, and narrated highlights.
- **Semantic color paired with text or inline SVG:** Pass/warn/fail colors must always ship with a readable label or consistent-stroke inline SVG icon — never color alone, never emoji icons on buttons or headers.
- **Typography discipline:**
  - One system sans-serif family for headings, controls, and prose (`>= 14–16px` body, `line-height: 1.65–1.72`).
  - Monospace **only** for code, file paths, IDs, and numerical readouts with `font-variant-numeric: tabular-nums`.
  - Give inline `<code>` bordered pill padding (`padding: 0.14em 0.42em; margin-inline: 0.08em`) so identifiers never run into adjacent prose.
  - Keep dense prose cards to **at most 2 columns** on desktop; use `minmax(0, 1fr)` and `min-width: 0` on every grid containing code blocks or nowrap text.
- **Visual graphics over ASCII box art:** Never draw diagrams with `+---+`, `┌─┐`, or `╔═╗`. Use HTML flow cards, CSS stacked bars, or inline SVG node/edge diagrams.
- **Restrained motion & accessibility:** Fast functional state transitions (`150ms ease-out`) only — no decorative bounce or page-load animations. Ship visible `:focus-visible` outlines, `:hover`/`:disabled` states, and clean `@media print` and mobile (`<= 390px`) layouts.
- **Clean in-place revisions:** When updating a lesson or fixing an error, rewrite it cleanly rather than keeping an audit trail of earlier mistakes.

## Host Theme Mode Matrix

| Mode | Styling | External Network | When to Use |
| --- | --- | --- | --- |
| `antigravity` | Allowlisted Tailwind CDN + host semantic CSS vars (`--background`, `--card`, `--content`, `--border`, `--foreground`, `--muted-foreground`, `--primary`, `--success`, `--warning`, `--error`, `--chart-1..6`). Zero `:root` overrides, zero hardcoded `bg-slate-`/`text-white` classes. | Only `https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js` | Rendering inside Antigravity side pane or artifact viewer. |
| `standalone` | Embedded semantic CSS stylesheet with crisp light default + `@media (prefers-color-scheme: dark)` deep slate workstation palette (`#0b0f17` canvas, `#131b2b` card, `#223047` border, `#38bdf8` accent, `#34d399`/`#fbbf24`/`#f87171` states). | **Zero** external URLs (100% offline). | Claude Code, Codex, Pi, or sharing a single HTML file directly. |

## 5 Visual Design Styles

### `workstation-lab`
- **Best for:** Hardware, GPUs, ML quantization, storage/RAM math, infrastructure, and performance tuning.
- **Layout grammar:** Top compact hardware/constraint pills, stacked capacity bar simulator comparing a familiar reference against the interactive target, tabular numeric stat row (`tabular-nums`), and 2-column formula/anatomy panels.
- **Signature widgets:** `slider-budget-sim`, `before-after-lab`, `file-code-explorer`.

### `editorial-explainer`
- **Best for:** Strategy, product design, economics, history, policy, and conceptual storytelling.
- **Layout grammar:** Generous whitespace, `65ch` reading measure, crisp numbered pull-quotes, side-by-side *Common Myth vs Reality* contrast cards, and calm chronological progression.
- **Signature widgets:** `stage-stepper`, `before-after-lab`, `jargon-decoder`.

### `diagram-studio`
- **Best for:** Distributed systems, networking, protocols, compiler pipelines, and multi-stage data flows.
- **Layout grammar:** Interactive inline SVG node-and-edge canvas (`min 12px` labels, high-contrast strokes) paired with a live clickable inspector pane detailing *input → transform → output* for the selected stage.
- **Signature widgets:** `flow-mode-toggle`, `stage-stepper`, `jargon-decoder`.

### `code-anatomy`
- **Best for:** Codebase onboarding, SDK/API walkthroughs, debugging post-mortems, and algorithm traces.
- **Layout grammar:** Split-pane file tree separating **Files You Edit** from **Files You Leave Alone**, syntax-clean multi-line code blocks (`overflow-x: auto`), and a *Symptom → Cause → Fix* troubleshooting grid.
- **Signature widgets:** `file-code-explorer`, `flow-mode-toggle`, `jargon-decoder`.

### `decision-matrix`
- **Best for:** Model/tool comparisons, architecture trade-offs, buy-vs-build choices, and vendor evaluations.
- **Layout grammar:** Interactive priority-weight sliders that live re-rank options, scenario preset pills, visual trade-off bars (Difficulty, Speed, Cost, Quality), and a crisp *Recommendation + Re-evaluate If* summary.
- **Signature widgets:** `decision-weights-and-jargon`, `slider-budget-sim`, `stage-stepper`.
