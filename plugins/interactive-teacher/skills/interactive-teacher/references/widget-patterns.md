# Reusable Interactive Widget Patterns

Use `scripts/lesson_catalog.py --show-widget <id>` to inspect just the single snippet you need instead of loading this entire file.

Each widget obeys the shared taste rules: `1px` borders, `12px` radius, single accent, `tabular-nums`, inline SVG icons only (no emoji), and zero hardcoded dark/light classes (uses semantic CSS variables shared by both `antigravity` and `standalone` modes).

<!-- WIDGET: slider-budget-sim -->
## `slider-budget-sim` — Capacity / Budget Simulator with Presets

Use when explaining limits (VRAM, RAM, latency, cost, bandwidth) against a fixed ceiling.

```html
<div class="it-card space-y-3">
  <div class="it-row-wrap" id="sim-presets">
    <button type="button" class="it-chip" data-preset="cold">Cold (20%)</button>
    <button type="button" class="it-chip" data-preset="warm">Warm (90%)</button>
  </div>
  <label class="it-field">
    <div class="it-between">
      <span>Cache Hit Rate</span>
      <span id="sim-readout" class="it-mono">20%</span>
    </div>
    <input id="sim-slider" type="range" min="0" max="100" step="5" value="20" class="it-range" />
  </label>
  <div class="it-bar-track">
    <div id="sim-bar-fill" class="it-bar-fill" style="width:20%"></div>
  </div>
  <div id="sim-verdict" class="it-note">Average latency: 40.4 ms</div>
</div>
```

```js
// Inside __LESSON_WIDGET_JS__
const SIM_PRESETS = { cold: 20, warm: 90 };
let simState = 'cold';
function renderSim(val) {
  const hit = Math.max(0, Math.min(100, Number(val)));
  const avgMs = (hit / 100) * 0.5 + (1 - hit / 100) * 50;
  document.getElementById('sim-slider').value = hit;
  document.getElementById('sim-readout').textContent = hit + '%';
  document.getElementById('sim-bar-fill').style.width = hit + '%';
  document.getElementById('sim-verdict').textContent =
    `Average latency: ${avgMs.toFixed(1)} ms (${hit >= 80 ? 'Fast' : 'Disk-bound'})`;
  document.querySelectorAll('#sim-presets [data-preset]').forEach(b => {
    b.dataset.active = String(b.dataset.preset === simState);
  });
}
document.querySelectorAll('#sim-presets [data-preset]').forEach(b => {
  b.addEventListener('click', () => { simState = b.dataset.preset; renderSim(SIM_PRESETS[simState]); });
});
document.getElementById('sim-slider').addEventListener('input', e => { simState = ''; renderSim(e.target.value); });
renderSim(20);
```

Cue hook inside `/*__CUE_CASES__*/`:
```js
if (cue.startsWith('sim:')) {
  const p = cue.slice(4);
  if (p in SIM_PRESETS) { simState = p; renderSim(SIM_PRESETS[p]); }
}
```
<!-- END_WIDGET -->

<!-- WIDGET: before-after-lab -->
## `before-after-lab` — Before / After Mechanism Lab

Use when showing *why* a naive method breaks and how one transformation fixes it (outliers vs rotation, unindexed vs indexed query, unbatched vs batched requests).

```html
<div class="it-card space-y-3" id="lab-card">
  <div class="it-between">
    <strong id="lab-title">Before Transform (Naive)</strong>
    <span id="lab-badge" class="it-badge" data-tone="error">HIGH ERROR</span>
  </div>
  <div class="it-row-wrap">
    <button type="button" class="it-chip" id="lab-before-btn" data-active="true">Before</button>
    <button type="button" class="it-chip" id="lab-after-btn" data-active="false">After</button>
  </div>
  <div class="it-grid-2" id="lab-metrics"></div>
  <p id="lab-explain" class="it-muted"></p>
</div>
```

```js
// Inside __LESSON_WIDGET_JS__
const LAB_STATES = {
  before: { title: 'Before Transform (Naive)', badge: 'HIGH ERROR', tone: 'error', metrics: [['Range', '12.4'], ['Loss', '100%']], explain: 'One outlier stretches the scale and flattens small values.' },
  after:  { title: 'After Transform (Balanced)', badge: 'LOW ERROR', tone: 'success', metrics: [['Range', '4.4'], ['Loss', '14%']], explain: 'Energy spreads evenly so finite precision preserves every value.' }
};
function renderLab(mode) {
  const s = LAB_STATES[mode] || LAB_STATES.before;
  document.getElementById('lab-title').textContent = s.title;
  const b = document.getElementById('lab-badge');
  b.textContent = s.badge; b.dataset.tone = s.tone;
  document.getElementById('lab-before-btn').dataset.active = String(mode === 'before');
  document.getElementById('lab-after-btn').dataset.active = String(mode === 'after');
  document.getElementById('lab-metrics').innerHTML = s.metrics
    .map(([k, v]) => `<div class="it-subpanel"><div class="it-label">${k}</div><div class="it-mono it-strong">${v}</div></div>`).join('');
  document.getElementById('lab-explain').textContent = s.explain;
}
document.getElementById('lab-before-btn').addEventListener('click', () => renderLab('before'));
document.getElementById('lab-after-btn').addEventListener('click', () => renderLab('after'));
renderLab('before');
```

Cue hook:
```js
if (cue.startsWith('lab:')) { renderLab(cue.slice(4)); }
```
<!-- END_WIDGET -->

<!-- WIDGET: stage-stepper -->
## `stage-stepper` — Multi-Stage Pipeline Stepper

Use for sequential workflows, lifecycles, request paths, or build-to-serve architectures.

```html
<div class="it-card space-y-3">
  <div class="it-between">
    <strong id="stage-heading">Lifecycle Steps</strong>
    <div class="it-row-wrap">
      <button type="button" class="it-chip" id="stage-prev">Prev</button>
      <button type="button" class="it-chip" id="stage-next">Next</button>
    </div>
  </div>
  <div id="stage-strip" class="it-grid-2"></div>
  <div id="stage-detail" class="it-subpanel"></div>
</div>
```

```js
// Inside __LESSON_WIDGET_JS__
const STAGES = [
  { tag: 'Step 1', title: 'Lookup in RAM', plain: 'Check the fast cache by key first.', analogy: 'Reaching straight for your desk drawer.' },
  { tag: 'Step 2', title: 'Miss & Backfill', plain: 'Fetch from durable storage, return it, and store a copy with TTL.', analogy: 'Walking to the garage once, then keeping the tool on the desk.' }
];
let activeStage = 0;
function renderStage(idx) {
  activeStage = (idx + STAGES.length) % STAGES.length;
  document.getElementById('stage-strip').innerHTML = STAGES.map((s, i) =>
    `<button type="button" class="it-chip it-left" data-s="${i}" data-active="${i === activeStage}">${s.tag}: ${s.title}</button>`
  ).join('');
  document.querySelectorAll('#stage-strip [data-s]').forEach(el =>
    el.addEventListener('click', () => renderStage(Number(el.dataset.s)))
  );
  const s = STAGES[activeStage];
  document.getElementById('stage-detail').innerHTML =
    `<div class="it-strong">${s.tag} — ${s.title}</div><p class="it-muted">${s.plain}</p><p class="it-note"><strong>Analogy:</strong> ${s.analogy}</p>`;
}
document.getElementById('stage-prev').addEventListener('click', () => renderStage(activeStage - 1));
document.getElementById('stage-next').addEventListener('click', () => renderStage(activeStage + 1));
renderStage(0);
```

Cue hook:
```js
if (cue.startsWith('stage:')) { renderStage(parseInt(cue.slice(6), 10) || 0); }
```
<!-- END_WIDGET -->

<!-- WIDGET: flow-mode-toggle -->
## `flow-mode-toggle` — Architecture Node Flow with Mode Switch

Use in `diagram-studio` or `code-anatomy` to compare how the same pipeline behaves under 2–3 modes without ASCII art.

```html
<div class="it-card space-y-3">
  <div class="it-row-wrap" id="flow-modes">
    <button type="button" class="it-chip" data-mode="baseline" data-active="true">Baseline</button>
    <button type="button" class="it-chip" data-mode="optimized" data-active="false">Optimized</button>
  </div>
  <div id="flow-nodes" class="it-grid-2"></div>
  <div id="flow-note" class="it-note"></div>
</div>
```

```js
// Inside __LESSON_WIDGET_JS__
const FLOW_MODES = {
  baseline: { note: 'Unchanged steps stay green; bottlenecks stand out.', nodes: [
    { name: '1. Input', badge: 'UNCHANGED', tone: 'success', text: 'Validates request shape.' },
    { name: '2. Compute', badge: 'SLOW', tone: 'warning', text: 'Reads uncompressed data.' }
  ]},
  optimized: { note: 'Only step 2 changes; step 1 stays untouched.', nodes: [
    { name: '1. Input', badge: 'UNCHANGED', tone: 'success', text: 'Validates request shape.' },
    { name: '2. Compute', badge: 'CHANGED', tone: 'info', text: 'Reads packed data on-the-fly.' }
  ]}
};
function renderFlow(mode) {
  const m = FLOW_MODES[mode] || FLOW_MODES.baseline;
  document.querySelectorAll('#flow-modes [data-mode]').forEach(b => b.dataset.active = String(b.dataset.mode === mode));
  document.getElementById('flow-nodes').innerHTML = m.nodes.map(n =>
    `<div class="it-subpanel space-y-1"><div class="it-between"><strong class="it-text-sm">${n.name}</strong><span class="it-badge" data-tone="${n.tone}">${n.badge}</span></div><div class="it-muted">${n.text}</div></div>`
  ).join('');
  document.getElementById('flow-note').textContent = m.note;
}
document.querySelectorAll('#flow-modes [data-mode]').forEach(b => b.addEventListener('click', () => renderFlow(b.dataset.mode)));
renderFlow('baseline');
```

Cue hook:
```js
if (cue.startsWith('flow:')) { renderFlow(cue.slice(5)); }
```
<!-- END_WIDGET -->

<!-- WIDGET: file-code-explorer -->
## `file-code-explorer` — Split-Pane Code & Change-Boundary Explorer

Use in `code-anatomy` and `workstation-lab` to clearly separate **Files You Edit** from **Files You Leave Alone**.

```html
<div class="it-card it-split">
  <div id="fx-list" class="space-y-2"></div>
  <div id="fx-detail" class="it-subpanel space-y-2"></div>
</div>
```

```js
// Inside __LESSON_WIDGET_JS__
const FX_FILES = [
  { id: 'config.py', group: 'EDIT', tone: 'warning', role: 'Declares limits.', change: 'Add new mode flag.', code: 'SUPPORTED_MODES = ("a", "b")' },
  { id: 'core.py', group: 'KEEP', tone: 'success', role: 'Stable math.', change: 'No changes needed.', code: '# Leave untouched' }
];
function renderFx(id) {
  const f = FX_FILES.find(x => x.id === id) || FX_FILES[0];
  document.getElementById('fx-list').innerHTML = FX_FILES.map(x =>
    `<button type="button" class="it-chip it-full it-between" data-fx="${x.id}" data-active="${x.id === f.id}"><span class="it-mono">${x.id}</span><span class="it-badge" data-tone="${x.tone}">${x.group}</span></button>`
  ).join('');
  document.querySelectorAll('#fx-list [data-fx]').forEach(b => b.addEventListener('click', () => renderFx(b.dataset.fx)));
  document.getElementById('fx-detail').innerHTML =
    `<div class="it-between"><strong class="it-mono">${f.id}</strong><span class="it-badge" data-tone="${f.tone}">${f.group}</span></div><p class="it-muted">${f.role} ${f.change}</p><pre class="it-codeblock"><code>${f.code}</code></pre>`;
}
renderFx(FX_FILES[0].id);
```

Cue hook:
```js
if (cue.startsWith('wf:')) { renderFx(cue.slice(3)); }
```
<!-- END_WIDGET -->

<!-- WIDGET: decision-weights-and-jargon -->
## `decision-weights-and-jargon` — Weighted Trade-Off Ranker & Jargon Decoder

Use in `decision-matrix` or Lesson 5 to let learners adjust priorities and click glossary terms inline.

```html
<div class="it-card space-y-3">
  <div class="it-grid-2">
    <label class="it-field"><div class="it-between"><span>Speed Priority</span><span id="dw-s-val" class="it-mono">5</span></div><input id="dw-s" type="range" min="1" max="10" value="5" class="it-range" /></label>
    <label class="it-field"><div class="it-between"><span>Simplicity Priority</span><span id="dw-e-val" class="it-mono">5</span></div><input id="dw-e" type="range" min="1" max="10" value="5" class="it-range" /></label>
  </div>
  <div id="dw-results" class="space-y-2"></div>
</div>
```

```js
// Inside __LESSON_WIDGET_JS__
const DW_OPTIONS = [
  { name: 'Option A (Offload)', speed: 4, simplicity: 9 },
  { name: 'Option B (Compressed Pure VRAM)', speed: 9, simplicity: 4 }
];
function renderDw() {
  const ws = Number(document.getElementById('dw-s').value);
  const we = Number(document.getElementById('dw-e').value);
  document.getElementById('dw-s-val').textContent = ws;
  document.getElementById('dw-e-val').textContent = we;
  const maxScore = (ws + we) * 10;
  const ranked = DW_OPTIONS.map(o => ({ ...o, score: o.speed * ws + o.simplicity * we })).sort((a, b) => b.score - a.score);
  document.getElementById('dw-results').innerHTML = ranked.map((o, i) =>
    `<div class="it-subpanel space-y-1"><div class="it-between"><strong>${i === 0 ? 'Recommended: ' : ''}${o.name}</strong><span class="it-mono">${Math.round((o.score / maxScore) * 100)} / 100</span></div><div class="it-bar-track"><div class="it-bar-fill" style="width:${(o.score / maxScore) * 100}%"></div></div></div>`
  ).join('');
}
['dw-s', 'dw-e'].forEach(id => document.getElementById(id).addEventListener('input', renderDw));
renderDw();
```

Cue hook:
```js
if (cue === 'dw:speed') { document.getElementById('dw-s').value = 9; document.getElementById('dw-e').value = 2; renderDw(); }
if (cue === 'dw:simple') { document.getElementById('dw-s').value = 3; document.getElementById('dw-e').value = 9; renderDw(); }
```
<!-- END_WIDGET -->
