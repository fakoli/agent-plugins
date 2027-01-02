# Dual-Track Voiceover Writing & Pacing

Good narration sounds like a calm, curious mentor sitting beside the learner — never a breathless README read aloud.

## Dual-Track Script Structure (`lessons.json`)

Every sentence stores **three** fields:

- `display` — Shown on screen as live captions. Keep authentic technical spelling, symbols, and units (`VRAM`, `2.2 bpw`, `recipe.py`, `±10.0`).
- `spoken` — Sent to TTS. Spell out acronyms, decimals, file extensions, and operators phonetically so the voice sounds completely natural.
- `cue` — Optional identifier (`"sim:warm"`, `"lab:after"`, `"pipe:2"`, `"wf:moe.py"`) executed automatically at the exact start timestamp of that sentence when **Auto-sync UI** is enabled.

## Phonetic Acronym & Symbol Table

| Written (`display`) | Spoken (`spoken`) |
| --- | --- |
| `VRAM` | `V-RAM` |
| `NVMe` | `N-V-M-e` |
| `PCIe` | `P-C-I-e` |
| `PTQ` / `QAD` | `P-T-Q` / `Q-A-D` |
| `FP8` / `FP32` / `BF16` | `F-P-8` / `F-P-32` / `B-F-16` |
| `NVFP4` | `N-V-F-P-4` |
| `CUDA` / `PTX` | `C-U-D-A` / `P-T-X` |
| `SwiGLU` | `Swi-G-L-U` |
| `2.2 bpw` | `two point two bits per weight` |
| `recipe.py` | `recipe dot p-y` |
| `moe.py` | `m-o-e dot p-y` |
| `HTTP 200` | `H-T-T-P two hundred` |
| `±10.0` | `plus or minus ten` |
| `→` / `×` | `to` / `times` |

## Pacing & Cadence Rules

- **Sentence length:** Aim for `14–26` words per sentence (5–13 seconds spoken). Break dense paragraphs into single-idea sentences.
- **Lesson length:** `6–12` sentences per lesson (~60–110 seconds). Five lessons land cleanly around `6–9` minutes total for the Guided Tour.
- **Breath pauses:** Concatenate sentence WAVs with `0.35s` of clean mono silence (`--gap 0.35`) so the learner has time to glance at the UI change triggered by each cue.
- **Cue choreography:** Point the learner's eye explicitly when a cue triggers (*"Notice the red outlier..."*, *"Now look at After Hadamard Rotation..."*, *"First, `recipe.py` lets Ignition..."*). Avoid changing more than one panel on a single sentence.

## TTS Provider Fallback Chain (`--provider auto`)

1. **`openai-tts` (Preferred when configured):** Any OpenAI-compatible `POST /v1/audio/speech` server (such as a local Anvil Voice MLX endpoint) declared via `~/.config/interactive-teacher/config.json`, `INTERACTIVE_TEACHER_TTS_URL` / `ANVIL_VOICE_TTS_URL`, or `--tts-url`. Probes `/health` first (2s timeout). Uses zero GPU on the authoring workstation when hosted remotely.
2. **`edge-tts` (CPU fallback):** Uses `uv run --no-project --with edge-tts` (default voice `en-US-AndrewNeural`), parses VTT subtitle timings, and transcodes to compact mono 24 kHz 32 kbps MP3 via `ffmpeg`.
3. **`none` (Zero-dependency offline fallback):** Computes realistic sentence timings (`~2.4 words/sec` + `--gap`), leaving `VOICEOVER_AUDIO` empty so the HTML player cleanly drives browser `speechSynthesis`, live captions, progress scrubbing, and `Auto-sync UI`.

## Audio Footprint Budget

Always encode embedded voiceover as **mono, 24 kHz, 32 kbps MP3** (`~240 KiB/min` binary, `~320 KiB/min` base64). An 8-minute 5-lesson classroom stays comfortably under `3 MiB` as one self-contained HTML file.
