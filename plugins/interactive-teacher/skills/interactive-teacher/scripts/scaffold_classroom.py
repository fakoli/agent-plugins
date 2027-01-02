#!/usr/bin/env python3
"""Scaffold a taste-compliant, responsive interactive-teacher HTML classroom shell."""

from __future__ import annotations

import argparse
import html as html_mod
import json
import sys
from pathlib import Path

STYLES = ("workstation-lab", "editorial-explainer", "diagram-studio", "code-anatomy", "decision-matrix")
TAILWIND_CDN = "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"

# Shared minimal semantic component classes using host vars in antigravity mode
# or self-contained palette vars in standalone mode. Zero hardcoded dark/light colors here.
SHARED_COMPONENT_CSS = """
    *, *::before, *::after { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; }
    body {
      background: var(--background);
      color: var(--foreground);
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 14px;
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }
    .it-shell { max-width: 1120px; margin: 0 auto; padding: 20px 16px 36px; display: flex; flex-direction: column; gap: 16px; min-width: 0; }
    .it-header, .it-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      min-width: 0;
    }
    .it-header { display: flex; flex-direction: column; gap: 12px; }
    .it-subpanel {
      background: var(--content);
      border: 1px solid var(--card-border);
      border-radius: 10px;
      padding: 12px 14px;
      min-width: 0;
    }
    .it-title { margin: 0; font-size: 1.35rem; font-weight: 600; letter-spacing: -0.015em; line-height: 1.25; }
    .it-h2 { margin: 0 0 4px; font-size: 1.05rem; font-weight: 600; line-height: 1.3; }
    .it-muted { margin: 0; color: var(--muted-foreground); font-size: 0.9rem; }
    .it-note { margin: 0; color: var(--muted-foreground); font-size: 0.85rem; }
    .it-label { color: var(--muted-foreground); font-size: 0.78rem; font-weight: 500; }
    .it-strong { font-weight: 600; color: var(--foreground); }
    .it-mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-variant-numeric: tabular-nums; }
    .it-text-sm { font-size: 0.875rem; }
    code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.85em;
      background: var(--content);
      border: 1px solid var(--card-border);
      border-radius: 5px;
      padding: 0.12em 0.4em;
      margin-inline: 0.06em;
      color: var(--code-foreground, var(--foreground));
    }
    .it-codeblock {
      margin: 0;
      padding: 12px 14px;
      border-radius: 8px;
      background: var(--card);
      border: 1px solid var(--border);
      overflow-x: auto;
      font-size: 0.8rem;
      line-height: 1.55;
    }
    .it-codeblock code { background: transparent; border: 0; padding: 0; margin: 0; }
    .it-tabs {
      display: flex;
      gap: 6px;
      overflow-x: auto;
      white-space: nowrap;
      padding-top: 10px;
      border-top: 1px solid var(--card-border);
    }
    .it-tab {
      appearance: none;
      border: 1px solid transparent;
      background: transparent;
      color: var(--muted-foreground);
      padding: 7px 12px;
      border-radius: 8px;
      font-size: 0.85rem;
      font-weight: 500;
      cursor: pointer;
      transition: background 150ms ease-out, color 150ms ease-out, border-color 150ms ease-out;
    }
    .it-tab:hover { color: var(--foreground); background: var(--content); }
    .it-tab[aria-selected="true"] { background: var(--primary); color: var(--primary-foreground); border-color: var(--primary); }
    .it-player {
      display: flex;
      flex-direction: column;
      gap: 8px;
      padding-top: 10px;
      border-top: 1px solid var(--card-border);
    }
    .it-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-size: 0.78rem; }
    .it-btn, .it-chip {
      appearance: none;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 11px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--content);
      color: var(--foreground);
      font-size: 0.8rem;
      font-weight: 500;
      cursor: pointer;
      transition: background 150ms ease-out, border-color 150ms ease-out, color 150ms ease-out;
    }
    .it-btn:hover, .it-chip:hover { border-color: var(--primary); }
    .it-btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .it-btn-primary, .it-chip[data-active="true"] {
      background: var(--primary);
      color: var(--primary-foreground);
      border-color: var(--primary);
    }
    .it-btn:focus-visible, .it-chip:focus-visible, .it-tab:focus-visible, .it-range:focus-visible, select:focus-visible {
      outline: 2px solid var(--primary);
      outline-offset: 2px;
    }
    .it-scrub-wrap {
      display: flex;
      align-items: center;
      gap: 8px;
      flex: 1 1 200px;
      min-width: 180px;
      padding: 5px 10px;
      border-radius: 8px;
      background: var(--content);
      border: 1px solid var(--card-border);
    }
    .it-range { width: 100%; accent-color: var(--primary); cursor: pointer; }
    .it-select-wrap {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 10px;
      border-radius: 8px;
      background: var(--content);
      border: 1px solid var(--card-border);
      color: var(--muted-foreground);
    }
    .it-select-wrap select { background: transparent; color: var(--foreground); border: 0; font-family: inherit; font-size: 0.8rem; cursor: pointer; }
    .it-caption {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
      padding: 10px 12px;
      border-radius: 8px;
      background: var(--content);
      border: 1px solid var(--card-border);
    }
    .it-caption-text { margin: 2px 0 0; font-size: 0.875rem; color: var(--foreground); line-height: 1.45; }
    .it-badge {
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--muted-foreground);
      font-size: 0.75rem;
      font-weight: 600;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      white-space: nowrap;
    }
    .it-badge[data-tone="success"] { color: var(--success); border-color: var(--success); }
    .it-badge[data-tone="warning"] { color: var(--warning); border-color: var(--warning); }
    .it-badge[data-tone="error"]   { color: var(--error); border-color: var(--error); }
    .it-badge[data-tone="info"]    { color: var(--primary); border-color: var(--primary); }
    .it-panel { display: flex; flex-direction: column; gap: 14px; min-width: 0; }
    .it-panel.hidden, .hidden { display: none !important; }
    .it-row-wrap { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
    .it-between { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }
    .it-grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; min-width: 0; }
    .it-split { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); gap: 12px; min-width: 0; }
    .it-field { display: flex; flex-direction: column; gap: 6px; font-size: 0.85rem; }
    .it-left { justify-content: flex-start; text-align: left; }
    .it-full { width: 100%; }
    .it-bar-track { width: 100%; height: 10px; border-radius: 999px; background: var(--content); border: 1px solid var(--card-border); overflow: hidden; }
    .it-bar-fill { height: 100%; background: var(--primary); transition: width 150ms ease-out; }
    .space-y-1 > * + * { margin-top: 4px; }
    .space-y-2 > * + * { margin-top: 8px; }
    .space-y-3 > * + * { margin-top: 12px; }
    .it-style-editorial-explainer .it-prose { max-width: 65ch; line-height: 1.72; font-size: 0.96rem; }
    @media (max-width: 720px) {
      .it-grid-2, .it-split { grid-template-columns: minmax(0, 1fr); }
      .it-card, .it-header { padding: 14px; }
    }
    @media print {
      .it-player, .it-tabs { display: none !important; }
      .it-panel.hidden { display: flex !important; page-break-before: always; }
      .it-card, .it-header { break-inside: avoid; }
    }
"""

# Standalone mode ships full light + dark palette variables (matching workstation aesthetic).
STANDALONE_THEME_CSS = """
    :root {
      --background: #f4f6f9;
      --content: #eef2f6;
      --card: #ffffff;
      --border: #cbd5e1;
      --card-border: #dce4ee;
      --foreground: #0f172a;
      --muted-foreground: #475569;
      --code-foreground: #0f172a;
      --primary: #0284c7;
      --primary-foreground: #ffffff;
      --success: #059669;
      --warning: #b45309;
      --error: #dc2626;
      --chart-1: #0284c7;
      --chart-2: #0d9488;
      --chart-3: #d97706;
      --chart-5: #4f46e5;
    }
    @media (prefers-color-scheme: dark) {
      :root {
        --background: #0b0f17;
        --content: #101622;
        --card: #131b2b;
        --border: #223047;
        --card-border: #1f2a3d;
        --foreground: #eef2f7;
        --muted-foreground: #9aa8be;
        --code-foreground: #eef2f7;
        --primary: #38bdf8;
        --primary-foreground: #082f49;
        --success: #34d399;
        --warning: #fbbf24;
        --error: #f87171;
        --chart-1: #38bdf8;
        --chart-2: #2dd4bf;
        --chart-3: #fbbf24;
        --chart-5: #818cf8;
      }
    }
"""

SVG_PLAY = '<svg width="13" height="13" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M4 2.5l9 5.5-9 5.5V2.5z"/></svg>'
SVG_PAUSE = '<svg width="13" height="13" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="3.5" y="2.5" width="3" height="11" rx="0.6"/><rect x="9.5" y="2.5" width="3" height="11" rx="0.6"/></svg>'
SVG_STOP = '<svg width="12" height="12" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="3" y="3" width="10" height="10" rx="1.2"/></svg>'


def build_html(title: str, subtitle: str, style: str, mode: str, lessons_data: dict) -> str:
    lessons = lessons_data.get("lessons", [])
    if not lessons:
        raise ValueError("lessons.json must contain a non-empty 'lessons' array")

    head_extra = (
        f'  <script src="{TAILWIND_CDN}"></script>\n  <style>{SHARED_COMPONENT_CSS}</style>'
        if mode == "antigravity"
        else f"  <style>{STANDALONE_THEME_CSS}{SHARED_COMPONENT_CSS}</style>"
    )

    tab_buttons = []
    panels = []
    tab_order = []
    tab_titles = {}
    for i, lesson in enumerate(lessons):
        lid = str(lesson["id"])
        tab_label = str(lesson.get("tab_label") or f"{i + 1}. {lesson.get('title', lid)}")
        ltitle = str(lesson.get("title") or tab_label)
        lsub = str(lesson.get("subtitle") or "")
        tab_order.append(lid)
        tab_titles[lid] = tab_label
        selected = "true" if i == 0 else "false"
        hidden_cls = "" if i == 0 else " hidden"
        tab_buttons.append(
            f'        <button type="button" role="tab" aria-selected="{selected}" data-tab="{html_mod.escape(lid)}" class="it-tab">{html_mod.escape(tab_label)}</button>'
        )
        panels.append(
            f"""    <section id="tab-{html_mod.escape(lid)}" class="it-panel{hidden_cls}" role="tabpanel">
      <div class="it-card space-y-2">
        <h2 class="it-h2">{html_mod.escape(ltitle)}</h2>
        <p class="it-muted">{html_mod.escape(lsub)}</p>
      </div>
      <!-- LESSON_BODY:{html_mod.escape(lid)} -->
      <div class="it-card">
        <p class="it-note">Add lesson visuals and interactive widgets inside <code>LESSON_BODY:{html_mod.escape(lid)}</code>.</p>
      </div>
    </section>"""
        )

    esc_title = html_mod.escape(title)
    esc_sub = html_mod.escape(subtitle)
    esc_style = html_mod.escape(style)
    n_lessons = len(lessons)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc_title}</title>
{head_extra}
</head>
<body class="it-style-{esc_style}">
  <div class="it-shell">
    <header class="it-header">
      <div class="it-between">
        <div class="space-y-1">
          <div class="it-row-wrap">
            <span class="it-badge" data-tone="info">{n_lessons}-Lesson Guide</span>
            <span class="it-badge">{esc_style}</span>
            <span class="it-badge" id="vo-engine-badge">Voiceover Ready</span>
          </div>
          <h1 class="it-title">{esc_title}</h1>
          <p class="it-muted">{esc_sub}</p>
        </div>
      </div>

      <nav class="it-tabs" role="tablist" aria-label="Lessons">
{chr(10).join(tab_buttons)}
      </nav>

      <div class="it-player">
        <div class="it-controls">
          <button type="button" id="vo-tour-btn" class="it-btn it-btn-primary">{SVG_PLAY}<span>Guided Tour ({n_lessons})</span></button>
          <button type="button" id="vo-play-btn" class="it-btn">{SVG_PLAY}<span>Play Lesson</span></button>
          <button type="button" id="vo-stop-btn" class="it-btn" disabled>{SVG_STOP}<span>Stop</span></button>
          <div class="it-scrub-wrap">
            <input id="vo-scrub" type="range" min="0" max="1000" value="0" aria-label="Lesson audio progress" class="it-range" />
            <span id="vo-time" class="it-mono it-label">0:00 / 0:00</span>
          </div>
          <label class="it-select-wrap">
            <span>Speed</span>
            <select id="vo-speed" aria-label="Playback speed">
              <option value="0.85">0.85x</option>
              <option value="1" selected>1.0x</option>
              <option value="1.15">1.15x</option>
              <option value="1.3">1.3x</option>
            </select>
          </label>
          <button type="button" id="vo-cc-btn" class="it-chip" data-active="true" aria-pressed="true">CC</button>
          <label class="it-select-wrap" style="cursor:pointer;">
            <input id="vo-sync-toggle" type="checkbox" checked style="accent-color:var(--primary);" />
            <span>Auto-sync UI</span>
          </label>
        </div>
        <div id="vo-caption-box" class="it-caption">
          <div class="space-y-1">
            <div class="it-row-wrap">
              <span id="vo-status-label" class="it-label it-mono">READY</span>
              <span id="vo-sentence-progress" class="it-badge hidden"></span>
            </div>
            <p id="vo-caption-text" class="it-caption-text">Click Guided Tour for the full narrated walkthrough or Play Lesson for this tab.</p>
          </div>
        </div>
      </div>
    </header>

{chr(10).join(panels)}
  </div>

  <script>
    (function () {{
      // voiceover-build: scaffold
      const VOICEOVER_AUDIO = /*__VOICEOVER_DATA__*/ {{}};
      const VOICEOVER_CUES = /*__VOICEOVER_CUES__*/ {{}};
      const TAB_ORDER = {json.dumps(tab_order)};
      const TAB_TITLES = {json.dumps(tab_titles)};
      const SVG_PLAY = {json.dumps(SVG_PLAY)};
      const SVG_PAUSE = {json.dumps(SVG_PAUSE)};

      const tabBtns = document.querySelectorAll('.it-tab');
      const tabPanels = document.querySelectorAll('.it-panel');
      let currentTab = TAB_ORDER[0];

      function setActiveTab(id) {{
        currentTab = id;
        tabBtns.forEach(b => b.setAttribute('aria-selected', String(b.dataset.tab === id)));
        tabPanels.forEach(p => p.classList.toggle('hidden', p.id !== 'tab-' + id));
      }}

      /*__LESSON_WIDGET_JS__*/

      function applyCue(cue) {{
        if (!cue || !voSyncToggle.checked || cue === lastCueKey) return;
        lastCueKey = cue;
        /*__CUE_CASES__*/
      }}

      const voTourBtn = document.getElementById('vo-tour-btn');
      const voPlayBtn = document.getElementById('vo-play-btn');
      const voStopBtn = document.getElementById('vo-stop-btn');
      const voScrub = document.getElementById('vo-scrub');
      const voTime = document.getElementById('vo-time');
      const voSpeed = document.getElementById('vo-speed');
      const voCcBtn = document.getElementById('vo-cc-btn');
      const voSyncToggle = document.getElementById('vo-sync-toggle');
      const voCaptionBox = document.getElementById('vo-caption-box');
      const voStatusLabel = document.getElementById('vo-status-label');
      const voSentenceProgress = document.getElementById('vo-sentence-progress');
      const voCaptionText = document.getElementById('vo-caption-text');
      const voEngineBadge = document.getElementById('vo-engine-badge');

      const audioEl = new Audio();
      audioEl.preload = 'none';
      const blobUrls = {{}};
      let playingTab = null;
      let isPlaying = false;
      let tourMode = false;
      let showCaptions = true;
      let lastCueKey = '';
      let isScrubbing = false;
      let timerId = null;
      let timerElapsed = 0;

      function fmtSec(sec) {{
        if (!Number.isFinite(sec) || sec <= 0) return '0:00';
        const s = Math.floor(sec);
        return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
      }}
      function getClipDuration(tab) {{
        const meta = VOICEOVER_CUES[tab];
        return meta && meta.duration ? meta.duration : 0;
      }}
      function getAudioSrc(tab) {{
        const b64 = VOICEOVER_AUDIO[tab];
        if (!b64) return null;
        if (blobUrls[tab]) return blobUrls[tab];
        try {{
          const bin = atob(b64);
          const bytes = new Uint8Array(bin.length);
          for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
          blobUrls[tab] = URL.createObjectURL(new Blob([bytes], {{ type: 'audio/mpeg' }}));
          return blobUrls[tab];
        }} catch (e) {{
          return 'data:audio/mpeg;base64,' + b64;
        }}
      }}
      function setBtnContent(btn, icon, label) {{
        btn.innerHTML = icon + '<span>' + label + '</span>';
      }}
      function updateButtons() {{
        const n = TAB_ORDER.length;
        if (isPlaying && tourMode) {{
          setBtnContent(voTourBtn, SVG_PAUSE, 'Pause Tour');
          setBtnContent(voPlayBtn, SVG_PLAY, 'Play Lesson');
        }} else if (isPlaying) {{
          setBtnContent(voTourBtn, SVG_PLAY, 'Guided Tour (' + n + ')');
          setBtnContent(voPlayBtn, SVG_PAUSE, 'Pause');
        }} else if (playingTab) {{
          setBtnContent(voTourBtn, SVG_PLAY, tourMode ? 'Resume Tour' : 'Guided Tour (' + n + ')');
          setBtnContent(voPlayBtn, SVG_PLAY, 'Resume');
        }} else {{
          setBtnContent(voTourBtn, SVG_PLAY, 'Guided Tour (' + n + ')');
          setBtnContent(voPlayBtn, SVG_PLAY, 'Play Lesson');
        }}
        voStopBtn.disabled = !(isPlaying || playingTab);
      }}
      function syncSentenceAndCue(tab, currentSec) {{
        const meta = VOICEOVER_CUES[tab];
        if (!meta || !meta.captions || !meta.captions.length) return;
        let idx = 0;
        for (let i = 0; i < meta.captions.length; i++) {{
          if (currentSec >= meta.captions[i].start - 0.12) idx = i;
        }}
        const entry = meta.captions[idx];
        voCaptionText.textContent = entry.text;
        voSentenceProgress.textContent = 'Sentence ' + (idx + 1) + ' / ' + meta.captions.length;
        voSentenceProgress.classList.remove('hidden');
        if (entry.cue) applyCue(entry.cue);
      }}
      function clearTimer() {{
        if (timerId !== null) {{ clearInterval(timerId); timerId = null; }}
      }}
      function stopAll() {{
        clearTimer();
        audioEl.pause();
        audioEl.currentTime = 0;
        if ('speechSynthesis' in window) window.speechSynthesis.cancel();
        isPlaying = false;
        playingTab = null;
        tourMode = false;
        lastCueKey = '';
        timerElapsed = 0;
        voScrub.value = 0;
        voTime.textContent = '0:00 / ' + fmtSec(getClipDuration(currentTab));
        voStatusLabel.textContent = 'READY';
        voSentenceProgress.classList.add('hidden');
        voCaptionText.textContent = 'Click Guided Tour for the full narrated walkthrough or Play Lesson for this tab.';
        updateButtons();
      }}
      function startTimerFallback(tab) {{
        const meta = VOICEOVER_CUES[tab];
        const dur = getClipDuration(tab) || 10;
        timerElapsed = 0;
        voEngineBadge.textContent = 'Browser TTS / Timer';
        if ('speechSynthesis' in window && meta && meta.text) {{
          window.speechSynthesis.cancel();
          const u = new SpeechSynthesisUtterance(meta.text);
          u.rate = parseFloat(voSpeed.value) || 1.0;
          window.speechSynthesis.speak(u);
        }}
        isPlaying = true;
        updateButtons();
        clearTimer();
        timerId = setInterval(() => {{
          if (!isPlaying || isScrubbing) return;
          timerElapsed += 0.25 * (parseFloat(voSpeed.value) || 1.0);
          voScrub.value = Math.round(Math.min(1, timerElapsed / dur) * 1000);
          voTime.textContent = fmtSec(Math.min(timerElapsed, dur)) + ' / ' + fmtSec(dur);
          syncSentenceAndCue(tab, timerElapsed);
          if (timerElapsed >= dur) {{ clearTimer(); handleEnded(); }}
        }}, 250);
      }}
      function startTab(tab, isTour) {{
        clearTimer();
        setActiveTab(tab);
        playingTab = tab;
        tourMode = isTour;
        lastCueKey = '';
        const dur = getClipDuration(tab);
        voStatusLabel.textContent = (isTour ? 'TOUR' : 'PLAYING') + ' · ' + TAB_TITLES[tab];
        voTime.textContent = '0:00 / ' + fmtSec(dur);
        syncSentenceAndCue(tab, 0);
        const src = getAudioSrc(tab);
        if (!src) {{ startTimerFallback(tab); return; }}
        voEngineBadge.textContent = 'Embedded Audio';
        audioEl.src = src;
        audioEl.playbackRate = parseFloat(voSpeed.value) || 1.0;
        audioEl.currentTime = 0;
        audioEl.play().then(() => {{ isPlaying = true; updateButtons(); }}).catch(() => startTimerFallback(tab));
      }}
      function handleEnded() {{
        clearTimer();
        if (tourMode && playingTab) {{
          const idx = TAB_ORDER.indexOf(playingTab);
          if (idx >= 0 && idx < TAB_ORDER.length - 1) {{
            startTab(TAB_ORDER[idx + 1], true);
            return;
          }}
          voStatusLabel.textContent = 'TOUR COMPLETE';
          isPlaying = false; tourMode = false; playingTab = null; updateButtons();
          return;
        }}
        voStatusLabel.textContent = 'FINISHED · ' + TAB_TITLES[currentTab];
        isPlaying = false; playingTab = null; updateButtons();
      }}

      tabBtns.forEach(btn => btn.addEventListener('click', () => {{
        setActiveTab(btn.dataset.tab);
        if (!isPlaying && !tourMode) {{
          voStatusLabel.textContent = 'READY · ' + TAB_TITLES[currentTab];
          voSentenceProgress.classList.add('hidden');
          voTime.textContent = '0:00 / ' + fmtSec(getClipDuration(currentTab));
          voScrub.value = 0;
        }}
      }}));
      audioEl.addEventListener('timeupdate', () => {{
        if (!playingTab || isScrubbing) return;
        const dur = Number.isFinite(audioEl.duration) && audioEl.duration > 0 ? audioEl.duration : getClipDuration(playingTab);
        voScrub.value = dur > 0 ? Math.round(Math.min(1, audioEl.currentTime / dur) * 1000) : 0;
        voTime.textContent = fmtSec(audioEl.currentTime) + ' / ' + fmtSec(dur);
        syncSentenceAndCue(playingTab, audioEl.currentTime);
      }});
      audioEl.addEventListener('ended', handleEnded);
      voTourBtn.addEventListener('click', () => {{
        if (isPlaying && tourMode) {{ audioEl.pause(); isPlaying = false; voStatusLabel.textContent = 'PAUSED TOUR'; updateButtons(); }}
        else if (!isPlaying && tourMode && playingTab && audioEl.src) {{ audioEl.play().then(() => {{ isPlaying = true; updateButtons(); }}); }}
        else startTab(TAB_ORDER[0], true);
      }});
      voPlayBtn.addEventListener('click', () => {{
        if (isPlaying && !tourMode) {{ audioEl.pause(); isPlaying = false; voStatusLabel.textContent = 'PAUSED'; updateButtons(); }}
        else if (!isPlaying && playingTab === currentTab && audioEl.src && !tourMode) {{ audioEl.play().then(() => {{ isPlaying = true; updateButtons(); }}); }}
        else startTab(currentTab, false);
      }});
      voStopBtn.addEventListener('click', stopAll);
      voSpeed.addEventListener('change', () => {{ audioEl.playbackRate = parseFloat(voSpeed.value) || 1.0; }});
      voScrub.addEventListener('input', () => {{
        isScrubbing = true;
        const tab = playingTab || currentTab;
        const dur = Number.isFinite(audioEl.duration) && audioEl.duration > 0 ? audioEl.duration : getClipDuration(tab);
        const sec = (parseInt(voScrub.value, 10) / 1000) * dur;
        voTime.textContent = fmtSec(sec) + ' / ' + fmtSec(dur);
        syncSentenceAndCue(tab, sec);
      }});
      voScrub.addEventListener('change', () => {{
        isScrubbing = false;
        const tab = playingTab || currentTab;
        const dur = Number.isFinite(audioEl.duration) && audioEl.duration > 0 ? audioEl.duration : getClipDuration(tab);
        const sec = (parseInt(voScrub.value, 10) / 1000) * dur;
        if (audioEl.src) audioEl.currentTime = sec;
        timerElapsed = sec;
      }});
      voCcBtn.addEventListener('click', () => {{
        showCaptions = !showCaptions;
        voCcBtn.setAttribute('aria-pressed', String(showCaptions));
        voCcBtn.dataset.active = String(showCaptions);
        voCaptionBox.classList.toggle('hidden', !showCaptions);
      }});

      voTime.textContent = '0:00 / ' + fmtSec(getClipDuration(TAB_ORDER[0]));
      updateButtons();
    }})();
  </script>
</body>
</html>
"""


def main() -> int:
    p = argparse.ArgumentParser(description="Scaffold a taste-compliant interactive-teacher HTML classroom.")
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", default="Interactive visual walkthrough with synced voiceover narration.")
    p.add_argument("--style", choices=STYLES, default="workstation-lab")
    p.add_argument("--mode", choices=("antigravity", "standalone"), default="standalone")
    p.add_argument("--lessons", required=True, type=Path, help="Path to lessons.json")
    p.add_argument("--out", required=True, type=Path, help="Output HTML draft path")
    args = p.parse_args()

    lessons_data = json.loads(args.lessons.read_text(encoding="utf-8"))
    out_html = build_html(args.title, args.subtitle, args.style, args.mode, lessons_data)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(out_html, encoding="utf-8")
    print(f"SCAFFOLD_OK: {args.out} ({len(out_html)} bytes, mode={args.mode}, style={args.style}, lessons={len(lessons_data['lessons'])})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
