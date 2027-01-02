#!/usr/bin/env python3
"""Idempotently embed base64 MP3 voiceover and exact sentence cues into classroom HTML."""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
from pathlib import Path


def replace_const_object(html: str, const_name: str, payload_json: str, placeholder_comment: str) -> str:
    marker = f"const {const_name} = {placeholder_comment} {{}};"
    if marker in html:
        return html.replace(marker, f"const {const_name} = {payload_json};", 1)
    # Support idempotent rebuilds when already populated
    pattern = rf"const {re.escape(const_name)} = \{{.*?\}};"
    new_html, count = re.subn(pattern, lambda _m: f"const {const_name} = {payload_json};", html, count=1, flags=re.S)
    if count != 1:
        raise ValueError(f"Could not find {const_name} placeholder or assignment in HTML")
    return new_html


def main() -> int:
    p = argparse.ArgumentParser(description="Embed voiceover MP3s and cue metadata into classroom HTML.")
    p.add_argument("--html", required=True, type=Path, help="Input scaffolded HTML file")
    p.add_argument("--meta", required=True, type=Path, help="Path to vo-meta.json from synthesize_voiceover.py")
    p.add_argument("--out", type=Path, default=None, help="Output HTML path (defaults to overwriting --html)")
    p.add_argument("--stamp", default="", help="Optional voiceover-build comment text")
    args = p.parse_args()

    meta = json.loads(args.meta.read_text(encoding="utf-8"))
    vo_dir = args.meta.parent
    lessons = meta.get("lessons", {})

    audio_map: dict[str, str] = {}
    cues_map: dict[str, dict] = {}
    total_s = 0.0
    total_sents = 0
    for lid, entry in lessons.items():
        audio_file = entry.get("audio_file")
        if audio_file:
            mp3_path = vo_dir / audio_file
            if mp3_path.is_file():
                audio_map[lid] = base64.b64encode(mp3_path.read_bytes()).decode("ascii")
        cues_map[lid] = {
            "duration": entry["duration"],
            "text": entry["text"],
            "captions": entry["captions"],
        }
        total_s += float(entry["duration"])
        total_sents += len(entry["captions"])

    html = args.html.read_text(encoding="utf-8")
    html = replace_const_object(html, "VOICEOVER_AUDIO", json.dumps(audio_map, separators=(",", ":")), "/*__VOICEOVER_DATA__*/")
    html = replace_const_object(html, "VOICEOVER_CUES", json.dumps(cues_map, separators=(",", ":")), "/*__VOICEOVER_CUES__*/")

    stamp = args.stamp or (
        f"{meta.get('engine', 'unknown')} {meta.get('model', '')} "
        f"voice={meta.get('voice', '')} {total_s:.2f}s {total_sents}-sentences"
    ).strip()
    html = re.sub(r"// voiceover-build: .*", lambda _m: f"// voiceover-build: {stamp}", html, count=1)

    out_path = args.out or args.html
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"BUILD_OK: {out_path} ({size_mb:.2f} MiB, audio_tracks={len(audio_map)}, sentences={total_sents}, total={total_s:.2f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
