---
system: cross-system
topic: authoring-offline-reference-plugins
spec_version: "Agent Skills v1 + Antigravity/Claude/Codex tri-dot"
source_url: https://agentskills.io/specification
retrieved_at: 2026-12-31
status: active
---

# Authoring Offline-First, Multi-Skill Reference Plugins

Synthesized from the `agentskills.io` specification, local plugin audits (`inference-systems`, `cloudflare`, `impeccable`), and the Antigravity customization guides.

## 1. Progressive Disclosure Tiers

Keep context lean by separating discovery metadata, working instructions, structured cards, and deep guides:

| Tier | Artifact | When Loaded | Target Budget |
|---|---|---|---|
| **Discovery** | `SKILL.md` YAML frontmatter (`name`, `description`) | Session startup | ~50–100 tokens/skill |
| **Activation** | `SKILL.md` body | On skill match | < 500 lines (ideally 60–120 lines) |
| **Tier 0** | `data/index.json` via `layout_ref.py index` / `docs` | On lookup/routing | Compact table across all systems |
| **Tier 1** | `skills/<skill>/data/tokens.json` & `references.json` | Single-entry query | ~150–400 tokens/entry |
| **Tier 2** | `skills/<skill>/references/<topic>.md` | Deep dive on demand | <= 1,200 tokens/file (hard cap 1,400) |

## 2. Cross-Harness Tri-Dot Plugin Packaging

To support Antigravity, Claude Code, and Codex cleanly from one directory without duplicate-manifest collisions:

- **Do NOT ship a root `plugin.json`** alongside dot-directory manifests.
- Ship all three synchronized manifests with identical `name` and `version`:
  - `.antigravity-plugin/plugin.json`: `name`, `displayName`, `version`, `description`, `logo`, `suggestedPrompts`
  - `.claude-plugin/plugin.json`: `name`, `version`, `description`, `keywords`
  - `.codex-plugin/plugin.json`: `name`, `version`, `description`, `skills` (`"./skills/"`), `keywords`, `interface`
- Resolve `<plugin-root>` as `../..` from every `SKILL.md` so scripts work identically across harnesses.

## 3. Offline-First Atomic Reference Rules

1. **System-grouped per-skill docs:** Keep each system's docs under `skills/<skill>/references/` so every skill stays standalone. Reserve `skills/layout-systems/references/` for cross-system guides.
2. **One concept per file:** Never bundle 4–6 unrelated topics into one thin doc; split so targeted reads cost ~300–900 tokens.
3. **Zero URL-only stubs:** Every `.md` file must be self-contained offline with exact measurement tables, normative rules, edge cases, model-failure traps, and concrete code snippets.
4. **Standardized YAML provenance frontmatter** on every reference `.md`:

```yaml
---
id: system:topic-slug      # or ids: [a, b] when two entries share one topic doc
system: material-3         # or cross-system
topic: topic-slug
spec_version: "Material Design 3 (2026)"
source_url: https://m3.material.io/...
retrieved_at: 2026-12-31
status: active             # active | provisional | superseded
---
```

5. **Call out model-failure traps explicitly:** Document upstream typos, omitted token steps (e.g., Fluent 2 has no `size440`), non-linear jumps (Carbon `$spacing-12`→`$spacing-13`), and strict-inequality dead zones so harnesses never hallucinate defaults.
6. **Encode domain math invariants in tests/validators:** Check sums and formulas programmatically (e.g., Ant Design 1440px compositions sum to `1440`; Carbon breakpoints satisfy `px == 2 * margin_px + columns * col_px`).

## 4. Dual-Path Access (CLI + Shell-Unavailable Fallback)

- Provide a zero-dependency **stdlib-only** Python CLI (`scripts/layout_ref.py`) supporting `index`, `docs`, `get`, `doc`, `tokens`, `search`, `compare`, `build-index`, and `validate`.
- Add a 2-line fallback in every `SKILL.md` (inspired by `impeccable`) pointing shell-restricted harnesses directly to `data/tokens.json` and `references/<topic>.md` via `read_file`.

## 5. Refresh / Add-a-System Validation Pipeline

1. Author or update `skills/<skill>/data/{tokens,references}.json` and `references/*.md` (strictly grounded in captured official docs).
2. Update `data/comparisons.json` and `skills/<skill>/SKILL.md` routing table.
3. Run:

```bash
python3 scripts/layout_ref.py build-index && \
python3 scripts/layout_ref.py validate && \
python3 -m unittest discover -s tests -v && \
uv run --script <skill-spec-lint>/scripts/skill_spec_lint.py .
```

4. Confirm live plugin discovery with `GetAllPlugins` (projected via `jq`).
