---
name: docs-and-cli-taste
description: >-
  Apply reusable product, documentation, and CLI UX taste standards when
  authoring or reviewing user-facing docs, static doc sites (MkDocs), API
  references, specs, or CLI onboarding flows: interactive init TUIs over shell
  scripts, flat Getting Started pages, visual diagrams over ASCII box art,
  spacious typography, readable API/schema tables, clean in-place revisions,
  and live desktop/mobile viewport verification.
---

# Product, Docs, and CLI UX Taste

Apply these standards whenever building or reviewing CLI installers, product documentation, API/schema references, issues/specs, or static documentation sites.

## 1. CLI Onboarding and UX

- **Interactive CLI TUI over shell scripts:** Ship setup and installer workflows as a step-by-step CLI subcommand (`<cli> init` supporting `--yes`, `--dry-run`, `--json`, and packaged templates) instead of copy-paste shell scripts or multi-line heredocs.
- **Short routine commands:** Keep day-to-day commands brief; load repeated non-secret options from a conventional config file and reference secrets from protected storage rather than long environment-variable preambles.

## 2. Information Architecture and Copy

- **Single flat `Getting Started` with zero duplication:** Consolidate onboarding into one flat `Getting Started` section. Never nest redundant navigation labels (such as `Manual -> Step-by-Step Manual`) or repeat setup steps across overlapping guides.
- **Clean in-place revisions:** When revising a flawed or stale issue, spec, or document, rewrite it cleanly in place with the corrected information rather than preserving an error-by-error audit of prior mistakes.
- **Human-readable API and schema docs:**
  - Open with a short copy-paste Quick Start snippet.
  - Group symbols into 2-column tables (`Symbol | Role`).
  - Format multi-parameter signatures in multi-line fenced code blocks and present indented JSON schema examples.
  - Never pack function signatures or schema definitions into single-line bullet walls.

## 3. Visuals, Typography, and Layout Breathing Room

- **Visual diagrams over ASCII box art:** Render architecture DAGs and pipeline overviews as generated visual block-diagram graphics (inspected visually for spelling and legibility) or Mermaid diagrams where appropriate — never ASCII box-frame art (`+---+`, `┌─┐`, `╔═╗`). Directory trees (`├──`/`└──`) remain allowed.
- **Spacious typography and layout:**
  - Maintain readable body text (`>= 16px`, `line-height: 1.68`–`1.72`).
  - Give inline `<code>` bordered pill padding and horizontal margins so prose and identifiers never visually collide.
  - Cap dense text cards at 2 columns on desktop.
  - Use `minmax(0, ...)` and `min-width: 0` on CSS grids containing nowrap code blocks to prevent horizontal overflow.
  - Keep a blank line before every Markdown list.

## 4. Static Docs Site Verification (MkDocs)

When authoring or revising MkDocs sites:
1. On subpages, wrap images in `<figure markdown="1">` with Markdown `![...](img/...)` paths so relative links resolve cleanly.
2. Enable `validation.links.anchors: warn` and run `mkdocs build --strict`.
3. Verify the live rendered site in a browser at both desktop (`1280×800`) and mobile (`390×844`) viewports:
   - Every navigation page returns HTTP `200`.
   - Every `<img>` has `naturalWidth > 0` and rendered `width > 0`.
   - Zero horizontal overflow (`scrollWidth <= clientWidth`).
