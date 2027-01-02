---
name: interactive-teacher
description: Turn unfamiliar technical or conceptual topics into grounded, novice-friendly, interactive HTML classrooms with paced dual-track voiceover narration and synced UI cues. Works across Antigravity, Claude Code, Codex, Pi, and standalone browsers with 5 tailored visual design styles and token-efficient scaffolding for any model size. Use when asked to teach a topic visually, explain a codebase/system like a teacher, build an interactive narrated walkthrough, or create a self-contained HTML explainer with audio.
---

# Interactive Teacher

Transform primary-source research into a **self-contained, taste-compliant, voice-narrated interactive HTML classroom** that teaches a novice step by step.

## Small-Model Token Budget Rule

**Never read every reference file at once.** Use `scripts/lesson_catalog.py` for progressive disclosure so any model stays lean and accurate:

1. Run `python3 <skill-dir>/scripts/lesson_catalog.py --list-styles` and `--list-widgets` (~15 lines total).
2. Read **only** the 1 chosen style (`--show-style <id>`) and the 1–2 widgets you actually need (`--show-widget <id>`).
3. Run `scripts/scaffold_classroom.py` to emit the entire HTML shell, CSS, tab bar, audio player, inline SVG icons, and cue engine automatically — never hand-write boilerplate from scratch.

Resolve `<skill-dir>` from this loaded `SKILL.md` directory (its parent folder).

## 6-Phase Workflow

### Phase 1 — Grounded Research & Fact Sheet

Never teach from memory guesses. Inspect primary sources first (repository files, CLI `--help`, hardware specs, configs, official docs, or verified web sources), then distill a 1-page **Fact Sheet** before designing lessons:

- Real numbers with units (never invented placeholder specs).
- 1 familiar real-world anchor (what the learner *already* knows or runs).
- Exact file paths / symbol names separated into *what changes* vs *what stays untouched*.
- 3–5 genuine novice hurdles or misconceptions.

See `references/research-and-curriculum.md` and `examples/fact-sheet-example.md` if you need the template.

### Phase 2 — Curriculum Decomposition & Style Selection

Organize 3–5 progressive lessons following the **5-Arc Teacher Blueprint**:

1. **Anchor & Constraints** — Start from something familiar; make the core math or tension obvious.
2. **Core Mechanism Lab** — Let the learner toggle *before vs after* to *see* the hard concept click.
3. **End-to-End Lifecycle** — Show the full pipeline or mental model with crisp stages.
4. **Under the Hood** — Separate what changes from what stays untouched; decode jargon inline.
5. **Decisions & Safe Ramp-Up** — Compare 2–3 paths, give a low-friction checklist, and add a *Symptom → Cause → Fix* cheat sheet.

Pick the single best visual style via `lesson_catalog.py --list-styles`:
`workstation-lab`, `editorial-explainer`, `diagram-studio`, `code-anatomy`, or `decision-matrix`.

### Phase 3 — Dual-Track Narration (`lessons.json`)

Write one `lessons.json` file (see `lesson_catalog.py --show-schema` or `examples/lessons-minimal.json`) where every sentence has:

- `display`: crisp, readable screen caption with real notation (`VRAM`, `2.2 bpw`, `recipe.py`).
- `spoken`: phonetic teacher prose for TTS (`V-RAM`, `two point two bits per weight`, `recipe dot p-y`).
- `cue`: optional UI sync ID (`"fit:nvfp4"`, `"pipe:2"`, `"lab:after"`) that highlights the matching control at the exact moment it is spoken.

Keep `14–26` words per sentence and `6–12` sentences per lesson. Read `references/voiceover-pacing.md` only if writing complex phonetic math or troubleshooting TTS.

### Phase 4 — Scaffold Shell & Fill Interactive Widgets

Run `scaffold_classroom.py` first so layout, responsive CSS, SVG icons, captions, scrubber, Guided Tour, and fallback audio are guaranteed valid:

```bash
python3 <skill-dir>/scripts/scaffold_classroom.py \
  --title "Your Topic Title" \
  --subtitle "Plain-English one-sentence promise" \
  --style workstation-lab \
  --mode antigravity \
  --lessons /path/to/lessons.json \
  --out /path/to/draft.html
```

- Use `--mode antigravity` when rendering inside Antigravity (allowlisted Tailwind + semantic host theme tokens; zero `:root` overrides).
- Use `--mode standalone` for Claude Code, Codex, Pi, or direct browser opening (100% offline self-contained CSS matching the restrained workstation palette, light + dark `prefers-color-scheme`, `@media print`, zero external network calls).

Then inspect only the 1–2 needed snippets with `lesson_catalog.py --show-widget <id>`, fill the `<!-- LESSON_BODY:<id> -->` HTML slots, add widget JS inside `/*__LESSON_WIDGET_JS__*/`, and wire every `cue` inside `/*__CUE_CASES__*/`.

### Phase 5 — Synthesize & Embed Voiceover

Run the multi-provider synthesizer (zero GPU load when routed to a local voice server or `edge-tts`):

```bash
python3 <skill-dir>/scripts/synthesize_voiceover.py \
  --input /path/to/lessons.json \
  --out-dir /path/to/vo-build \
  --provider auto

python3 <skill-dir>/scripts/build_classroom.py \
  --html /path/to/draft.html \
  --meta /path/to/vo-build/vo-meta.json \
  --out /path/to/classroom.html
```

`--provider auto` checks `~/.config/interactive-teacher/config.json` / env vars for an OpenAI-compatible `/v1/audio/speech` server (such as Anvil Voice), falls back to CPU `edge-tts` via `uv`, and falls back to offline reading-speed timings with browser `speechSynthesis`.

### Phase 6 — Validate & Deliver

Always run the deterministic quality gate before handing back the HTML:

```bash
python3 <skill-dir>/scripts/validate_classroom.py \
  --html /path/to/classroom.html \
  --mode antigravity \
  --require-audio
```

- Drop `--require-audio` if synthesized with `--provider none`.
- Match `--mode` to the scaffold mode (`antigravity` or `standalone`).
- **In Antigravity:** save the final HTML in the active artifact directory using the native file-creation tool with `ArtifactMetadata: { UserFacing: true, RequestFeedback: false, Summary: "..." }` and return a clickable `file://` link (no `<agent-embed>` for multi-tab classrooms).
- **In other harnesses:** save the final HTML in the user's chosen output folder and return its clickable path plus how to open it and click **Guided Tour**.

## Non-Negotiable Taste Guardrails

- Restrained `1px` borders (`12px` radius) — never stacked drop shadows or nested cards.
- One active accent color for primary buttons, active tabs, and slider tracks.
- Semantic status colors always paired with text labels or consistent-stroke inline SVG icons (never color alone, never emoji as UI icons).
- One system sans font + monospace only for code, IDs, paths, and `tabular-nums` measurements; bordered pill padding on inline `<code>`.
- Max 2 columns for dense prose cards; `minmax(0, 1fr)` + `min-width: 0` on code grids; zero ASCII box-frame art (`┌─┐`, `+---+`).
- Functional `150ms` transitions only, visible `:focus-visible` outlines, and clean mobile (`<= 390px`) stacking.

## Phase Routing Table

| Phase | Load Only When Needed |
| --- | --- |
| 1. Research & curriculum | `references/research-and-curriculum.md`, `examples/fact-sheet-example.md` |
| 2. Style choice & taste | `scripts/lesson_catalog.py --list-styles` (full rules: `references/taste-and-styles.md`) |
| 3. Narration & cues | `examples/lessons-minimal.json` (phonetics: `references/voiceover-pacing.md`) |
| 4. HTML shell & widgets | `scripts/scaffold_classroom.py`, `scripts/lesson_catalog.py --show-widget <id>` |
| 5. Voiceover & embed | `scripts/synthesize_voiceover.py`, `scripts/build_classroom.py` |
| 6. Validation gate | `scripts/validate_classroom.py` |
