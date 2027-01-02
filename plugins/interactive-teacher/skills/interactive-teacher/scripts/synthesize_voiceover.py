#!/usr/bin/env python3
"""Multi-provider sentence-synced voiceover synthesizer (stdlib-only Python 3.12+).

Provider priority in --provider auto:
  1. openai-tts: OpenAI-compatible POST /v1/audio/speech (configured via user-local
     ~/.config/interactive-teacher/config.json, env vars, or CLI flags).
  2. edge-tts:   CPU-only fallback via `uv run --no-project --with edge-tts`.
  3. none:       Zero-dependency offline reading-speed estimates for browser TTS.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

CONFIG_PATH = Path.home() / ".config" / "interactive-teacher" / "config.json"


def load_user_config() -> dict:
    if not CONFIG_PATH.is_file():
        return {}
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def probe_health(tts_url: str, timeout: float = 2.0) -> bool:
    parsed = urllib.parse.urlparse(tts_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False
    health_url = f"{parsed.scheme}://{parsed.netloc}/health"
    try:
        req = urllib.request.Request(health_url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= resp.status < 300
    except Exception:
        return False


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def have_media_tools() -> bool:
    return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


def synth_openai_tts(lessons: list[dict], out_dir: Path, *, url: str, model: str, voice: str,
                     api_key: str, gap: float, bitrate: str, sample_rate: int) -> dict:
    if not have_media_tools():
        raise RuntimeError("ffmpeg and ffprobe are required for openai-tts concatenation")
    gap_wav = out_dir / "_gap.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
         "-i", f"anullsrc=r={sample_rate}:cl=mono", "-t", str(gap),
         "-c:a", "pcm_s16le", str(gap_wav)],
        check=True,
    )
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    meta_lessons: dict[str, dict] = {}
    for lesson in lessons:
        lid = str(lesson["id"])
        sents = lesson["sentences"]
        norm_wavs: list[Path] = []
        captions: list[dict] = []
        cursor = 0.0
        for idx, s in enumerate(sents):
            spoken = str(s.get("spoken") or s["display"])
            display = str(s["display"])
            cue = s.get("cue")
            raw_wav = out_dir / f"_{lid}-{idx:02d}.wav"
            norm_wav = out_dir / f"_{lid}-{idx:02d}-norm.wav"
            payload = {"model": model, "input": spoken, "response_format": "wav"}
            if voice:
                payload["voice"] = voice
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=60) as resp:
                if not (200 <= resp.status < 300):
                    raise RuntimeError(f"TTS HTTP {resp.status} for {lid}[{idx}]")
                data = resp.read()
                if len(data) < 512:
                    raise RuntimeError(f"TTS audio too small ({len(data)} bytes) for {lid}[{idx}]")
                raw_wav.write_bytes(data)
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav),
                 "-ac", "1", "-ar", str(sample_rate), "-c:a", "pcm_s16le", str(norm_wav)],
                check=True,
            )
            dur = ffprobe_duration(norm_wav)
            captions.append({"start": round(cursor, 2), "text": display, "cue": cue})
            norm_wavs.append(norm_wav)
            cursor += dur
            if idx < len(sents) - 1:
                norm_wavs.append(gap_wav)
                cursor += gap

        concat_txt = out_dir / f"_{lid}-concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in norm_wavs) + "\n", encoding="utf-8")
        out_mp3 = out_dir / f"vo-{lid}.mp3"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
             "-i", str(concat_txt), "-ac", "1", "-ar", str(sample_rate),
             "-b:a", bitrate, str(out_mp3)],
            check=True,
        )
        final_dur = ffprobe_duration(out_mp3)
        meta_lessons[lid] = {
            "duration": round(final_dur, 2),
            "bytes": out_mp3.stat().st_size,
            "audio_file": out_mp3.name,
            "text": " ".join(str(s["display"]) for s in sents),
            "captions": captions,
        }
    return {"engine": "openai-tts", "model": model, "voice": voice or "default", "lessons": meta_lessons}


def parse_vtt_starts(path: Path) -> list[tuple[float, str]]:
    txt = path.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", txt.strip())
    out: list[tuple[float, str]] = []
    for b in blocks:
        lines = [ln.strip() for ln in b.splitlines() if ln.strip()]
        if not lines or lines[0].startswith("WEBVTT"):
            continue
        ts_idx = 0 if "-->" in lines[0] else 1
        if ts_idx >= len(lines) or "-->" not in lines[ts_idx]:
            continue
        start_s = lines[ts_idx].split("-->")[0].strip().replace(",", ".")
        parts = start_s.split(":")
        sec = float(parts[-1]) + 60.0 * float(parts[-2]) + (3600.0 * float(parts[-3]) if len(parts) == 3 else 0.0)
        out.append((round(sec, 2), " ".join(lines[ts_idx + 1:])))
    return out


def synth_edge_tts(lessons: list[dict], out_dir: Path, *, voice: str, bitrate: str, sample_rate: int) -> dict:
    if shutil.which("uv") is None or not have_media_tools():
        raise RuntimeError("uv, ffmpeg, and ffprobe are required for edge-tts fallback")
    meta_lessons: dict[str, dict] = {}
    for lesson in lessons:
        lid = str(lesson["id"])
        sents = lesson["sentences"]
        full_spoken = " ".join(str(s.get("spoken") or s["display"]) for s in sents)
        raw_mp3 = out_dir / f"_edge-{lid}.mp3"
        vtt_path = out_dir / f"_edge-{lid}.vtt"
        out_mp3 = out_dir / f"vo-{lid}.mp3"
        subprocess.run(
            ["uv", "run", "--no-project", "--with", "edge-tts", "edge-tts",
             "--voice", voice, "--text", full_spoken,
             "--write-media", str(raw_mp3), "--write-subtitles", str(vtt_path)],
            check=True,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_mp3),
             "-ac", "1", "-ar", str(sample_rate), "-b:a", bitrate, str(out_mp3)],
            check=True,
        )
        dur = ffprobe_duration(out_mp3)
        vtt_cues = parse_vtt_starts(vtt_path)
        captions: list[dict] = []
        for idx, s in enumerate(sents):
            start = vtt_cues[idx][0] if idx < len(vtt_cues) else round((idx / max(1, len(sents))) * dur, 2)
            captions.append({"start": start, "text": str(s["display"]), "cue": s.get("cue")})
        meta_lessons[lid] = {
            "duration": round(dur, 2),
            "bytes": out_mp3.stat().st_size,
            "audio_file": out_mp3.name,
            "text": " ".join(str(s["display"]) for s in sents),
            "captions": captions,
        }
    return {"engine": "edge-tts", "model": "edge-tts", "voice": voice, "lessons": meta_lessons}


def synth_none(lessons: list[dict], *, gap: float) -> dict:
    meta_lessons: dict[str, dict] = {}
    for lesson in lessons:
        lid = str(lesson["id"])
        sents = lesson["sentences"]
        cursor = 0.0
        captions: list[dict] = []
        for idx, s in enumerate(sents):
            display = str(s["display"])
            words = max(1, len(display.split()))
            est_dur = max(2.2, words / 2.4)
            captions.append({"start": round(cursor, 2), "text": display, "cue": s.get("cue")})
            cursor += est_dur + (gap if idx < len(sents) - 1 else 0.0)
        meta_lessons[lid] = {
            "duration": round(cursor, 2),
            "bytes": 0,
            "audio_file": None,
            "text": " ".join(str(s["display"]) for s in sents),
            "captions": captions,
        }
    return {"engine": "none", "model": "browser-tts", "voice": "system", "lessons": meta_lessons}


def main() -> int:
    p = argparse.ArgumentParser(description="Synthesize sentence-synced lesson voiceover.")
    p.add_argument("--input", required=True, type=Path, help="Path to lessons.json")
    p.add_argument("--out-dir", required=True, type=Path, help="Directory for MP3 files and vo-meta.json")
    p.add_argument("--provider", choices=("auto", "openai-tts", "edge-tts", "none"), default="auto")
    p.add_argument("--tts-url", default="", help="OpenAI-compatible /v1/audio/speech URL")
    p.add_argument("--model", default="", help="TTS model name")
    p.add_argument("--voice", default="", help="TTS voice ID")
    p.add_argument("--edge-voice", default="", help="Fallback edge-tts voice name")
    p.add_argument("--gap", type=float, default=None, help="Silence gap between sentences in seconds")
    p.add_argument("--bitrate", default="", help="MP3 bitrate (default 32k)")
    p.add_argument("--sample-rate", type=int, default=None, help="Sample rate in Hz (default 24000)")
    args = p.parse_args()

    cfg = load_user_config()
    tts_url = args.tts_url or os.environ.get("INTERACTIVE_TEACHER_TTS_URL") or os.environ.get("ANVIL_VOICE_TTS_URL") or cfg.get("tts_url", "")
    model = args.model or os.environ.get("INTERACTIVE_TEACHER_TTS_MODEL") or cfg.get("model", "tts-1")
    voice = args.voice or os.environ.get("INTERACTIVE_TEACHER_TTS_VOICE") or cfg.get("voice", "")
    api_key = os.environ.get("INTERACTIVE_TEACHER_TTS_API_KEY", "")
    edge_voice = args.edge_voice or cfg.get("fallback_edge_voice", "en-US-AndrewNeural")
    gap = args.gap if args.gap is not None else float(cfg.get("gap_seconds", 0.35))
    bitrate = args.bitrate or str(cfg.get("bitrate", "32k"))
    sample_rate = args.sample_rate if args.sample_rate is not None else int(cfg.get("sample_rate", 24000))

    lessons_data = json.loads(args.input.read_text(encoding="utf-8"))
    lessons = lessons_data.get("lessons", [])
    if not lessons:
        raise SystemExit("lessons.json must contain a non-empty 'lessons' array")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    provider = args.provider
    meta: dict | None = None

    if provider in ("auto", "openai-tts"):
        if tts_url and (provider == "openai-tts" or probe_health(tts_url)):
            try:
                meta = synth_openai_tts(
                    lessons, args.out_dir, url=tts_url, model=model, voice=voice,
                    api_key=api_key, gap=gap, bitrate=bitrate, sample_rate=sample_rate,
                )
            except Exception as exc:
                if provider == "openai-tts":
                    raise SystemExit(f"openai-tts failed: {exc}")
                print(f"WARN: openai-tts unavailable ({exc}); falling back", file=sys.stderr)
        elif provider == "openai-tts":
            raise SystemExit("openai-tts requested but no --tts-url / config tts_url provided")

    if meta is None and provider in ("auto", "edge-tts"):
        try:
            meta = synth_edge_tts(lessons, args.out_dir, voice=edge_voice, bitrate=bitrate, sample_rate=sample_rate)
        except Exception as exc:
            if provider == "edge-tts":
                raise SystemExit(f"edge-tts failed: {exc}")
            print(f"WARN: edge-tts unavailable ({exc}); falling back to offline timer estimates", file=sys.stderr)

    if meta is None:
        meta = synth_none(lessons, gap=gap)

    meta_path = args.out_dir / "vo-meta.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    total_s = sum(v["duration"] for v in meta["lessons"].values())
    print(f"SYNTH_OK: engine={meta['engine']} voice={meta['voice']} lessons={len(meta['lessons'])} total={total_s:.2f}s meta={meta_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
