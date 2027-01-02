# Interactive Teacher

Cross-harness plugin for turning unfamiliar technical or conceptual topics into grounded, self-contained, voice-narrated interactive HTML classrooms. Works across **Antigravity**, **Claude Code**, **Codex**, **Pi**, and any host supporting Agent Skills (`SKILL.md`).

## Getting Started

1. Invoke the `interactive-teacher` skill in any supported harness (for example: *"Explain this repository to me like a teacher with an interactive narrated walkthrough"*).
2. Configure optional local TTS defaults at `~/.config/interactive-teacher/config.json` (never stored in the plugin):

```json
{
  "tts_url": "http://127.0.0.1:30111/v1/audio/speech",
  "model": "gradium/phonon-31m-en",
  "voice": "miles",
  "fallback_edge_voice": "en-US-AndrewNeural",
  "gap_seconds": 0.35,
  "bitrate": "32k",
  "sample_rate": 24000
}
```

When no TTS endpoint is configured or reachable, `synthesize_voiceover.py --provider auto` falls back cleanly to CPU-only `edge-tts` (if `uv` is available) and then to offline reading-speed timings paired with browser `speechSynthesis`.

## Included Scripts

All scripts under `skills/interactive-teacher/scripts/` use the Python 3.12+ standard library only (`ffmpeg`/`ffprobe` optional for audio encoding, `node` optional for JS syntax verification).

| Script | Role |
| --- | --- |
| `lesson_catalog.py` | Token-efficient progressive-disclosure inspector (`--list-styles`, `--list-widgets`, `--show-style`, `--show-widget`, `--show-schema`). |
| `scaffold_classroom.py` | Generates a taste-compliant, responsive HTML classroom shell in `antigravity` or offline `standalone` mode with pre-wired player, tabs, SVG icons, and cue hooks. |
| `synthesize_voiceover.py` | Synthesizes dual-track narration sentence-by-sentence via OpenAI-compatible TTS, `edge-tts`, or offline timer estimates into `vo-meta.json` and compact mono MP3s. |
| `build_classroom.py` | Idempotently embeds base64 MP3 audio and exact sentence-level cues into the classroom HTML. |
| `validate_classroom.py` | Deterministic gate checking CSP/URL allowlists, theme tokens, zero ASCII box-frame art, cue coverage, audio payloads, and JS syntax. |

## Design Styles

- `workstation-lab` — Hardware, ML, infrastructure, systems, and capacity math.
- `editorial-explainer` — Strategy, product, research, history, and conceptual storytelling.
- `diagram-studio` — Architecture, networking, protocols, pipelines, and multi-stage flows.
- `code-anatomy` — Codebase onboarding, APIs, algorithms, and debugging walkthroughs.
- `decision-matrix` — Trade-off evaluations, model/tool comparisons, and priority-weighted rankings.

## Cross-Harness Discovery

- **Antigravity:** `.antigravity-plugin/plugin.json`
- **Claude Code:** `.claude-plugin/plugin.json`
- **Codex:** `.codex-plugin/plugin.json`
- **Pi / Generic Agent Skills:** symlink `skills/interactive-teacher/` into `~/.agents/skills/` and harness skill directories.
