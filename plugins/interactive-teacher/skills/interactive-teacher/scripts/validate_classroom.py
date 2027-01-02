#!/usr/bin/env python3
"""Deterministic quality, CSP, theme, taste, cue, and JS validator for interactive-teacher HTML."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ALLOWLISTED_TAILWIND = "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"
ASCII_BOX_CHARS = set("┌┐└┘├┤┬┴┼─│╔╗╚╝═║")


def extract_inline_scripts(html: str) -> list[str]:
    blocks = re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>", html, flags=re.S)
    return [b for b in blocks if b.strip()]


def main() -> int:
    p = argparse.ArgumentParser(description="Validate an interactive-teacher HTML classroom.")
    p.add_argument("--html", required=True, type=Path)
    p.add_argument("--mode", choices=("antigravity", "standalone"), default="standalone")
    p.add_argument("--require-audio", action="store_true", help="Fail if any lesson lacks embedded MP3 audio.")
    args = p.parse_args()

    html = args.html.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []

    # 1. External URL allowlist
    urls = re.findall(r'(?:src|href)=["\'](https?://[^"\']+)["\']', html)
    if args.mode == "antigravity":
        bad_urls = [u for u in urls if u != ALLOWLISTED_TAILWIND]
        if bad_urls:
            errors.append(f"Disallowed external URLs in antigravity mode: {bad_urls}")
    else:
        bad_urls = [u for u in urls if u != ALLOWLISTED_TAILWIND]
        if bad_urls:
            errors.append(f"Disallowed external URLs in standalone mode: {bad_urls}")
        if ALLOWLISTED_TAILWIND in urls:
            warnings.append("Standalone mode references Tailwind CDN; prefer fully offline CSS.")

    # 2. Antigravity theme hygiene
    if args.mode == "antigravity":
        for pat, desc in [
            (r":root\s*\{", "local :root color overrides forbidden in antigravity mode"),
            (r"var\(--vscode-", "host-internal var(--vscode-*) forbidden"),
            (r"var\(--app-", "host-internal var(--app-*) forbidden"),
            (r"\bbg-slate-", "hardcoded bg-slate-* class forbidden"),
            (r"\bbg-gray-", "hardcoded bg-gray-* class forbidden"),
            (r"\btext-white\b", "hardcoded text-white class forbidden"),
            (r"\btext-black\b", "hardcoded text-black class forbidden"),
        ]:
            if re.search(pat, html):
                errors.append(desc)

    # 3. Taste hygiene: zero ASCII box-frame art inside rendered content
    html_no_script = re.sub(r"<script.*?</script>", "", html, flags=re.S)
    found_box = sorted(ch for ch in ASCII_BOX_CHARS if ch in html_no_script)
    if found_box or re.search(r"\+-{3,}\+", html_no_script):
        errors.append(f"ASCII box-frame art detected ({''.join(found_box) or '+---+'}). Use HTML/SVG diagrams.")

    # 4. VOICEOVER_AUDIO & VOICEOVER_CUES contract
    m_audio = re.search(r"const VOICEOVER_AUDIO = (\{.*?\});", html, flags=re.S)
    m_cues = re.search(r"const VOICEOVER_CUES = (\{.*?\});", html, flags=re.S)
    if not m_audio or not m_cues:
        errors.append("Missing VOICEOVER_AUDIO or VOICEOVER_CUES constants.")
        audio_obj, cues_obj = {}, {}
    else:
        try:
            audio_obj = json.loads(m_audio.group(1))
            cues_obj = json.loads(m_cues.group(1))
        except ValueError as exc:
            errors.append(f"Invalid JSON in VOICEOVER_AUDIO/VOICEOVER_CUES: {exc}")
            audio_obj, cues_obj = {}, {}

    if cues_obj:
        # Strip embedded JSON blobs before checking whether cue prefixes are handled in JS code.
        code_only = re.sub(r"const VOICEOVER_AUDIO = \{.*?\};", "", html, flags=re.S)
        code_only = re.sub(r"const VOICEOVER_CUES = \{.*?\};", "", code_only, flags=re.S)
        for lid, c in cues_obj.items():
            if not isinstance(c, dict) or not c.get("captions"):
                errors.append(f"Lesson {lid!r} has missing or empty captions in VOICEOVER_CUES.")
                continue
            if args.require_audio:
                payload = audio_obj.get(lid, "")
                if not isinstance(payload, str) or len(payload) < 2000:
                    errors.append(f"Lesson {lid!r} missing embedded audio payload (--require-audio).")
            for entry in c["captions"]:
                cue = entry.get("cue")
                if not cue:
                    continue
                prefix = cue.split(":", 1)[0] + ":" if ":" in cue else cue
                if prefix not in code_only and cue not in code_only:
                    errors.append(f"Cue {cue!r} in lesson {lid!r} has no matching handler reference in JS.")

    # 5. Inline JS syntax check via node
    inline = extract_inline_scripts(html)
    if not inline:
        errors.append("No inline <script> block found.")
    elif shutil.which("node") is not None:
        for idx, code in enumerate(inline):
            res = subprocess.run(["node", "--check"], input=code, text=True, capture_output=True)
            if res.returncode != 0:
                errors.append(f"JS syntax error in inline script #{idx + 1}: {res.stderr.strip()}")
    else:
        warnings.append("node not installed; skipped JS syntax check.")

    total_s = sum(float(v.get("duration", 0)) for v in cues_obj.values()) if cues_obj else 0.0
    total_sents = sum(len(v.get("captions", [])) for v in cues_obj.values()) if cues_obj else 0

    for w in warnings:
        print(f"WARN: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print(f"VALIDATE_FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1

    print(
        f"VALIDATE_OK: mode={args.mode} lessons={len(cues_obj)} audio_tracks={len(audio_obj)} "
        f"sentences={total_sents} duration={total_s:.2f}s warnings={len(warnings)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
