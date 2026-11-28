"""Static multi-section renderer for the global figure spec.

Turns `charttools.shell.build_figure()` output into ONE self-contained HTML page:

  * one SECTION per row (section + window_label + "N sessions" heading), holding a
    stack of per-session Lightweight-Charts panes -- the same pane recipe
    `charttools/pages/spike_chart.html` uses for a single section;
  * pages from `figure["pages"]` (chunks of `per_page` SECTIONS) as visible blocks
    driven by prev/next buttons -- pure client-side, no server, no hash routing;
  * spike_minutes as series markers, `bands` as vertical line primitives, event
    markers by family -- each layer drawn only where the payload carries it;
  * a missing layer is a visible in-pane NOTE ("bands: MISSING in payload"), never
    an empty chart that reads as a measured zero.

NO CDN, EVER
------------
cdn.plot.ly and unpkg are blocked from this host, so the page reuses the vendored
ESM under charttools/vendor/ through the same ROOT-RELATIVE ABSOLUTE import map as
spike_chart.html. `scripts/` is the served root (charttools/serve.py), so
`/charttools/vendor/...` resolves and a bare `lightweight-charts` specifier does too.

The figure is embedded as `<script type="application/json">`, never interpolated
into JS source: one parser, no quoting bugs, and the data stays inspectable.

Run:
  python -m charttools.render --default --out charttools/pages/all_sections.html --open-hint
Then:
  python charttools/serve.py     # http://127.0.0.1:8765/charttools/pages/all_sections.html
"""
from __future__ import annotations

import argparse
import html as _html
import json
import sys
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parents[1]        # .../miniend/scripts (served root)
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

sys.path.insert(0, str(Path(__file__).resolve().parent))  # folder-name agnostic
import shell  # noqa: E402

DEFAULT_OUT = "charttools/pages/all_sections.html"
MAX_BYTES = 400 * 1024
SERVE_BASE = "http://127.0.0.1:8765/"

# Same import map as charttools/pages/spike_chart.html -- ROOT-RELATIVE ABSOLUTE.
IMPORT_MAP = {
    "imports": {
        "lightweight-charts": "/charttools/vendor/lightweight-charts.production.mjs",
        "fancy-canvas": "/charttools/vendor/fancy-canvas.mjs",
    }
}

CSS = """
  :root {
    color-scheme: light dark;
    --bg: #ffffff; --fg: #1a1d21; --muted: #667085; --card: #ffffff;
    --line: #d7dce3; --accent: #2962ff; --spike: #d98200; --vol: rgba(120,140,170,0.55);
    --grid: rgba(130,145,165,0.20); --warn: #b42318; --warnbg: #fef3f2; --ok: #067647;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #0f1216; --fg: #e6e9ef; --muted: #98a2b3; --card: #151a20;
      --line: #26303b; --grid: rgba(140,155,175,0.18); --warn: #fda29b; --warnbg: #2a1414;
    }
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 16px 18px 40px; background: var(--bg); color: var(--fg);
    font: 12px/1.45 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  }
  header { position: sticky; top: 0; z-index: 5; background: var(--bg);
           border-bottom: 1px solid var(--line); padding-bottom: 8px; margin-bottom: 12px; }
  h1 { font-size: 15px; margin: 0 0 4px; font-weight: 600; }
  h1 .schema { color: var(--muted); font-weight: 400; }
  .totals { color: var(--muted); font-variant-numeric: tabular-nums; }
  .totals b { color: var(--fg); font-weight: 600; }
  nav.pager { display: flex; gap: 6px; align-items: center; margin-top: 8px; }
  nav.pager button {
    font: inherit; padding: 3px 10px; border: 1px solid var(--line); border-radius: 5px;
    background: var(--card); color: var(--fg); cursor: pointer;
  }
  nav.pager button:disabled { opacity: .4; cursor: default; }
  #page-label { color: var(--muted); min-width: 11ch; text-align: center;
                font-variant-numeric: tabular-nums; }
  .page[hidden] { display: none; }
  section.sheet { border: 1px solid var(--line); border-radius: 8px; background: var(--card);
                  margin: 0 0 16px; overflow: hidden; }
  .sheet-head { padding: 8px 10px; border-bottom: 1px solid var(--line); }
  .sheet-head h2 { font-size: 12.5px; margin: 0; font-weight: 600; display: flex;
                   flex-wrap: wrap; gap: 10px; align-items: baseline; }
  .sheet-head h2 .sec { color: var(--accent); }
  .sheet-head h2 .sessions { color: var(--muted); font-weight: 500; }
  .meta { color: var(--muted); margin-top: 3px; font-variant-numeric: tabular-nums; }
  .bands-list { color: var(--muted); margin-top: 3px; }
  .bands-list code { color: var(--fg); }
  .missing { margin-top: 5px; color: var(--warn); background: var(--warnbg);
             border: 1px solid currentColor; border-radius: 5px; padding: 3px 7px;
             display: inline-block; margin-right: 6px; font-weight: 600; }
  .pane { border-top: 1px solid var(--line); }
  .pane:first-child { border-top: 0; }
  .pane-head { display: flex; gap: 12px; align-items: baseline; padding: 2px 10px;
               color: var(--muted); font-size: 10.5px; font-variant-numeric: tabular-nums; }
  .pane-head .date { color: var(--fg); font-weight: 600; }
  .pane-head .spikes { color: var(--spike); }
  .chart { width: 100%; }
  #log { margin-top: 14px; font: 11px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace;
         color: var(--muted); }
  #log .ok { color: var(--ok); }
  #log .bad { color: var(--warn); font-weight: 700; }
  details { margin-top: 10px; color: var(--muted); }
  details code { color: var(--fg); }
"""


# ---------------------------------------------------------------------------
# html helpers
# ---------------------------------------------------------------------------
def _esc(value: Any) -> str:
    """Escape for text nodes and double-quoted attributes."""
    return _html.escape("" if value is None else str(value), quote=True)


def _json_for_script(obj: Any) -> str:
    """Compact JSON safe inside <script type="application/json">.

    `</` is the only sequence that can close the element early; the escaped form
    `<\\/` is still valid JSON and parses back to the same text.
    """
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False,
                      default=str).replace("</", "<\\/")


def _hhmm(minute: Any) -> str:
    try:
        m = int(minute)
    except (TypeError, ValueError):
        return str(minute)
    return f"{m // 60:02d}:{m % 60:02d}"


# ---------------------------------------------------------------------------
# pages: figure["pages"] is the authority (chunks of per_page SECTIONS)
# ---------------------------------------------------------------------------
def _pages(figure: dict, per_page: int) -> list[list[int]]:
    """[[section index, ...], ...] -- one inner list per visible page block."""
    n = len(figure.get("panes") or [])
    raw = figure.get("pages")
    out: list[list[int]] = []
    if isinstance(raw, list) and raw:
        for page in raw:
            idxs = page.get("pane_indexes") if isinstance(page, dict) else None
            if not isinstance(idxs, list):
                out = []
                break
            clean = [i for i in idxs if isinstance(i, int) and 0 <= i < n]
            if not clean:
                out = []
                break
            out.append(clean)
    if not out:
        pp = max(1, int(per_page))
        out = [list(range(i, min(i + pp, n))) for i in range(0, n, pp)]
    return out


# ---------------------------------------------------------------------------
# one section row
# ---------------------------------------------------------------------------
def _section_html(pane: dict, index: int) -> str:
    section = str(pane.get("section") or "?")
    label = str(pane.get("window_label") or "?")
    series = pane.get("series") or []
    minutes = pane.get("minutes") or []
    bands = pane.get("bands") or []
    markers = pane.get("markers") or {}
    n_events = sum(len(v or []) for v in markers.values()) if pane.get("has_events") else 0

    span = ""
    if len(minutes) >= 2:
        span = f"minutes {_hhmm(minutes[0])}–{_hhmm(minutes[-1])} ({len(minutes)} bars)"
    elif minutes:
        span = f"minutes {_hhmm(minutes[0])} ({len(minutes)} bars)"

    meta = [f"{len(series)} session series", span or "minutes MISSING",
            f"spikes {pane.get('spike_count', 0)}",
            f"bands {len(bands)}" if pane.get("has_bands") else "bands MISSING",
            f"events {n_events}" if pane.get("has_events") else "events MISSING"]
    if pane.get("instrument"):
        meta.insert(0, str(pane["instrument"]))

    # MISSING notes: presence of the KEY is the fact, not truthiness.
    notes: list[str] = []
    if not pane.get("has_bands"):
        notes.append("bands: MISSING in payload — no 'bands' key; not a measured zero.")
    elif not bands:
        notes.append("bands: none published (key present, empty list — a measured zero).")
    if not pane.get("has_events"):
        notes.append("events: MISSING in payload — no 'events' key; not a measured zero.")
    note_html = "".join(f'<div class="missing">{_esc(n)}</div>' for n in notes)

    band_html = ""
    if bands:
        items = []
        for b in bands:
            b = b if isinstance(b, dict) else {"label": str(b)}
            items.append(
                f'<code>{_esc(b.get("start", "?"))}–{_esc(b.get("end", "?"))}</code>'
                f' {_esc(b.get("kind", ""))}'
                f' — {_esc(b.get("label", ""))}'
            )
        band_html = '<div class="bands-list">bands: ' + " · ".join(items) + "</div>"

    return f"""
    <section class="sheet" data-section="{_esc(section)}" data-pane="{index}">
      <div class="sheet-head">
        <h2>
          <span class="sec">{_esc(section)}</span>
          <span class="win">{_esc(label)}</span>
          <span class="sessions">{len(series)} sessions</span>
        </h2>
        <div class="meta">{_esc(" · ".join(meta))}</div>
        {band_html}
        {note_html}
      </div>
      <div class="panes" data-panes="{index}"></div>
    </section>"""


# ---------------------------------------------------------------------------
# the JS bootstrap (same recipe as spike_chart.html, generalised)
# ---------------------------------------------------------------------------
JS = r"""
const LWC = await import('lightweight-charts');
const figure = JSON.parse(document.getElementById('figure').textContent);

const logEl = document.getElementById('log');
function log(msg, cls) {
  const d = document.createElement('div');
  if (cls) d.className = cls;
  d.textContent = msg;
  logEl.appendChild(d);
}
function fatal(msg) {
  document.body.dataset.failed = '1';
  log('FAILED: ' + msg, 'bad');
}
window.addEventListener('error', e => fatal(e.message || String(e)));
window.addEventListener('unhandledrejection', e => fatal(String(e.reason)));

const css = getComputedStyle(document.documentElement);
const v = (name, fb) => (css.getPropertyValue(name) || '').trim() || fb;
const ACCENT = v('--accent', '#2962ff');
const SPIKE = v('--spike', '#d98200');
const VOL = v('--vol', 'rgba(120,140,170,0.55)');
const GRID = v('--grid', 'rgba(130,145,165,0.2)');
const TXT = v('--muted', '#667085');

// Event families get distinct colours; a family we have never seen still draws,
// just in the neutral tone, so no payload branch is needed here.
const FAMILY_COLOR = {
  ladder: '#7a5af8', smc: '#0f9d8f', consumption: '#d98200',
};
const FAMILY_SHAPE = { ladder: 'square', smc: 'arrowDown', consumption: 'circle' };
const BAND_COLOR = { core: '#f79009', scan: '#12b76a', study: '#5b8cff' };

const PANE_H = 128;                 // 17 stacked panes per section stay scannable
const charts = [];                  // one record per LWC chart, in DOM order
let bandLines = 0;
let spikeMarkers = 0;
let eventMarkers = 0;

function chartOptions() {
  return {
    width: 600, height: PANE_H,   // explicit; fitAll() corrects width after layout
    layout: { background: { color: 'transparent' }, textColor: TXT, fontSize: 9, attributionLogo: false },
    grid: { vertLines: { color: GRID }, horzLines: { color: GRID } },
    rightPriceScale: { borderColor: GRID, scaleMargins: { top: 0.10, bottom: 0.26 } },
    timeScale: {
      timeVisible: true, secondsVisible: false, borderColor: GRID,
      // MEASURED (CDP, 68 charts): fixLeftEdge + fixRightEdge + rightOffset:0 +
      // lockVisibleTimeRangeOnResize:true at CREATION pins the view to LWC's
      // empty-chart default logical range {from:0,to:1}; barSpacing then reported
      // 689 px per bar on a 1378 px canvas and setVisibleLogicalRange was ignored.
      // The range is applied explicitly after layout + setData instead, so nothing
      // here may pre-lock it.
      tickMarkFormatter: t => (typeof t === 'number' ? hhmm(t * 1000) : String(t)),
    },
    crosshair: {
      mode: 0,
      vertLine: { color: ACCENT, width: 1, labelBackgroundColor: ACCENT },
      horzLine: { color: ACCENT, width: 1, labelBackgroundColor: ACCENT },
    },
    handleScroll: { mouseWheel: true, pressedMouseMove: true, horzTouchDrag: false, vertTouchDrag: false },
    handleScale: { axisPressedMouseMove: false, mouseWheel: false, pinch: false },
    localization: { timeFormatter: t => (typeof t === 'number' ? hhmm(t * 1000) : String(t)) },
  };
}

const hhmm = ms => new Date(ms).toISOString().slice(11, 16);
const hhmmOfMinute = m => String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');

// MEASURED (vendor vertical-line.js 1.0.1): VerticalLine(time, opts) is attached
// to a series with series.attachPrimitive(line); `draggable: false` keeps band
// delimiters read-only so they cannot be mistaken for user annotations.
let VerticalLine = null;
try {
  ({ VerticalLine } = await import('/charttools/vendor/vertical-line.js'));
} catch (err) {
  log('vertical-line primitive unavailable (bands fall back to text only): ' + err, 'bad');
}

const minuteOfHHMM = s => {
  const p = String(s == null ? '' : s).split(':');
  if (p.length < 2 || p[0] === '' || p[1] === '') return null;
  const h = Number(p[0]), m = Number(p[1]);
  return Number.isFinite(h) && Number.isFinite(m) ? h * 60 + m : null;
};

function buildSection(pane, si) {
  const host = document.querySelector('.panes[data-panes="' + si + '"]');
  if (!host) return;
  const minutes = Array.isArray(pane.minutes) ? pane.minutes : [];
  const N = minutes.length;
  if (!N) {
    const warn = document.createElement('div');
    warn.className = 'missing';
    warn.textContent = 'minutes: MISSING in payload — cannot place a pane on the clock.';
    host.appendChild(warn);
    return;
  }
  const idxOf = new Map(minutes.map((m, i) => [m, i]));
  const BASE = Date.UTC(2026, 0, 1, 0, 0, 0) / 1000 + minutes[0] * 60;
  const timeAt = i => BASE + i * 60;
  const clampIdx = i => Math.max(0, Math.min(N - 1, i));

  // events: family -> date -> [{minute, ...}] (deduped, in-frame only)
  const eventsByDate = new Map();
  for (const [family, list] of Object.entries(pane.markers || {})) {
    for (const ev of list || []) {
      if (!ev) continue;
      const minute = Number(ev.minute);
      if (!Number.isFinite(minute)) continue;
      if (idxOf.get(minute) === undefined) continue;      // out of this frame
      // one mark per (date, minute): 700 identical ladder tags on one bar is noise
      const key = String(ev.date) + '|' + minute + '|' + family;
      if (!eventsByDate.has(String(ev.date))) eventsByDate.set(String(ev.date), new Map());
      const bucket = eventsByDate.get(String(ev.date));
      if (!bucket.has(key)) bucket.set(key, { minute, family, kind: ev.kind || '' });
    }
  }

  const bands = (pane.bands || []).map(b => {
    const a = minuteOfHHMM(b && b.start), z = minuteOfHHMM(b && b.end);
    return (a === null || z === null) ? null : { ...b, aIdx: clampIdx(a - minutes[0]), zIdx: clampIdx(z - minutes[0]) };
  }).filter(Boolean);

  for (const session of pane.series || []) {
    const wrap = document.createElement('section');
    wrap.className = 'pane';
    wrap.dataset.date = session.date;

    const head = document.createElement('div');
    head.className = 'pane-head';
    const closeVals = (session.close || []).filter(x => x !== null && x !== undefined);
    const lo = closeVals.length ? Math.min(...closeVals) : NaN;
    const hi = closeVals.length ? Math.max(...closeVals) : NaN;
    const stats = [
      [String(session.date), 'date'],
      ['bars ' + (session.bars ?? closeVals.length), null],
      ['spikes ' + (session.spike_minutes || []).length, 'spikes'],
      [Number.isFinite(lo) ? lo.toFixed(2) + ' → ' + hi.toFixed(2) : 'range —', 'range'],
      ['bands ' + bands.length, null],
    ];
    for (const [text, cls] of stats) {
      const span = document.createElement('span');
      if (cls) span.className = cls;
      span.textContent = text;
      head.appendChild(span);
    }
    const chartEl = document.createElement('div');
    chartEl.className = 'chart';
    wrap.appendChild(head);
    wrap.appendChild(chartEl);
    host.appendChild(wrap);

    const chart = LWC.createChart(chartEl, chartOptions());
    chart.__el = chartEl;

    const close = chart.addSeries(LWC.LineSeries, {
      color: ACCENT, lineWidth: 1.5, lastValueVisible: true, priceLineVisible: true,
      priceLineColor: ACCENT, priceLineStyle: 2, crosshairMarkerVisible: true,
      priceFormat: { type: 'price', precision: 2, minMove: 0.25 },
      title: '',
    });
    const volume = chart.addSeries(LWC.HistogramSeries, {
      priceFormat: { type: 'volume' }, priceScaleId: '', color: VOL,
      lastValueVisible: false, priceLineVisible: false,
    });
    volume.priceScale().applyOptions({ scaleMargins: { top: 0.82, bottom: 0 } });

    const lineData = [], volData = [];
    const closes = session.close || [], vols = session.volume || [];
    for (let i = 0; i < N; i++) {
      const c = closes[i];
      if (c === null || c === undefined) continue;        // nulls are gaps, not bars
      const t = timeAt(i);
      lineData.push({ time: t, value: c });
      const vol = vols[i];
      if (vol !== null && vol !== undefined) volData.push({ time: t, value: vol, color: VOL });
    }
    close.setData(lineData);
    volume.setData(volData);

    const markers = [];
    for (const m of session.spike_minutes || []) {
      const i = idxOf.get(m);
      if (i === undefined) continue;
      markers.push({ time: timeAt(i), position: 'belowBar', color: SPIKE, shape: 'circle', size: 1, text: '' });
    }
    const buckets = eventsByDate.get(String(session.date));
    if (buckets) {
      for (const ev of buckets.values()) {
        const i = idxOf.get(ev.minute);
        if (i === undefined) continue;
        markers.push({
          time: timeAt(i), position: 'aboveBar',
          color: FAMILY_COLOR[ev.family] || '#8f9db0',
          shape: FAMILY_SHAPE[ev.family] || 'circle', size: 1, text: '',
        });
      }
    }
    markers.sort((a, b) => a.time - b.time);
    if (LWC.createSeriesMarkers) {
      LWC.createSeriesMarkers(close, markers);
    } else if (typeof close.setMarkers === 'function') {
      close.setMarkers(markers);
    }
    spikeMarkers += (session.spike_minutes || []).filter(m => idxOf.get(m) !== undefined).length;
    eventMarkers += buckets ? buckets.size : 0;

    // bands: two vertical delimiters per published window, on the close series
    for (const band of bands) {
      for (const [i, dashed] of [[band.aIdx, false], [band.zIdx, true]]) {
        if (!VerticalLine) break;
        try {
          const line = new VerticalLine(timeAt(i), {
            color: BAND_COLOR[band.kind] || '#8f9db0',
            width: 1,
            lineStyle: dashed ? 2 : 0,
            draggable: false,
            showLabel: !dashed,
            labelText: String(band.kind || 'band'),
            labelTextColor: '#ffffff',
            labelBackgroundColor: BAND_COLOR[band.kind] || '#8f9db0',
            tickVisible: false,
            hitTestTolerance: 0,
          });
          close.attachPrimitive(line);
          bandLines++;
        } catch (err) {
          console.warn('band line failed at ' + hhmmOfMinute(minutes[i]) + ': ' + err);
        }
      }
    }

    chart.__close = close;
    charts.push({ chart, el: chartEl, n: N, section: pane.section, date: session.date });
  }
}

// ---------------------------------------------------------------------------
// layout + shared x
// ---------------------------------------------------------------------------
function fitAll() {
  const visible = document.querySelector('.page:not([hidden]) .panes') || document.querySelector('.panes');
  const w = Math.max(Math.round(visible ? visible.clientWidth : 0), 240);
  for (const rec of charts) {
    try {
      if (typeof rec.chart.resize === 'function') rec.chart.resize(w, PANE_H, true);
      else rec.chart.applyOptions({ width: w, height: PANE_H });
    } catch (err) {
      console.warn('resize failed: ' + err);
    }
  }
  return w;
}

const MAX_N = charts.reduce((a, r) => Math.max(a, r.n), 1);
const FULL = { from: 0, to: MAX_N - 1 };
let lastPushed = null;
const sameRange = (a, b) =>
  !!a && !!b && Math.abs(a.from - b.from) < 1e-6 && Math.abs(a.to - b.to) < 1e-6;
const clampRange = (range, n) => ({
  from: Math.max(0, Math.min(range.from, n - 1)),
  to: Math.max(0, Math.min(range.to, n - 1)),
});

// Same guarded pattern as spike_chart.html: ignore an echo whose endpoints already
// match what we last pushed. No time-based suppression -- that silently swallows a
// real second drag landing inside the window.
function applyRange(range) {
  lastPushed = { from: range.from, to: range.to };
  for (const rec of charts) {
    try {
      rec.chart.timeScale().setVisibleLogicalRange(clampRange(range, rec.n));
    } catch (err) {
      console.warn('range apply failed: ' + err);
    }
  }
}

// ---------------------------------------------------------------------------
// pagination: figure.pages -> visible blocks. No server, no hash routing.
// ---------------------------------------------------------------------------
const blocks = Array.from(document.querySelectorAll('.page'));
const pageLabel = document.getElementById('page-label');
const prevBtn = document.getElementById('prev');
const nextBtn = document.getElementById('next');
let cur = 0;

function showPage(i) {
  cur = Math.max(0, Math.min(blocks.length - 1, i));
  blocks.forEach((b, k) => { b.hidden = k !== cur; });
  pageLabel.textContent = 'page ' + (cur + 1) + ' / ' + blocks.length;
  prevBtn.disabled = cur === 0;
  nextBtn.disabled = cur === blocks.length - 1;
  requestAnimationFrame(() => {
    fitAll();
    // re-apply after the block becomes visible: a display:none chart ignores the
    // first range push (LWC applies visible-range changes in an rAF chain).
    if (!rangesInitialized) { initializeRanges(); return; }
    applyRange(lastPushed || FULL);
  });
}

try {
  (figure.panes || []).forEach((pane, si) => buildSection(pane, si));

  fitAll();
  window.addEventListener('resize', fitAll);

  // MEASURED (CDP, 68 charts, 1378 px canvases): a page loaded while the document is
  // hidden/occluded leaves charts on LWC's EMPTY-chart default logical range
  // {from:0,to:1} with barSpacing 689 px/bar, because range work is applied inside a
  // rAF chain and rAF does not tick for a hidden document. Manual fitContent() in a
  // visible frame takes the same chart to a full view (barSpacing ~22 px on 1378 px).
  // CRITICAL: fitting a chart that sits in a display:none block RESETS it to the
  // {0,1}/689 default and throws, so only charts in the visible page block may be fit.
  let rangesInitialized = true;      // LWC's own auto-fit is correct when visible
  function refitVisible() {
    for (const rec of charts) {
      if (rec.el.offsetParent === null) continue;   // hidden block: leave it alone
      try { rec.chart.timeScale().fitContent(); } catch (err) { console.warn('fit failed: ' + err); }
    }
    window.__rangeReady = true;
  }
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') requestAnimationFrame(refitVisible);
  });

  for (const rec of charts) {
    rec.chart.timeScale().subscribeVisibleLogicalRangeChange(range => {
      if (!range) return;
      if (sameRange(range, lastPushed)) return;     // our own echo, already applied
      applyRange(range);                            // a real user change -> follow it
    });
  }

  prevBtn.addEventListener('click', () => showPage(cur - 1));
  nextBtn.addEventListener('click', () => showPage(cur + 1));
  document.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') showPage(cur - 1);
    if (e.key === 'ArrowRight') showPage(cur + 1);
  });

  showPage(0);

  const stats = () => ({
    sections: (figure.panes || []).length,
    pages: blocks.length,
    page: cur + 1,
    charts: charts.length,
    bandLines,
    spikeMarkers,
    eventMarkers,
    bands: (figure.panes || []).reduce((a, p) => a + (p.bands || []).length, 0),
    missingNotes: document.querySelectorAll('.missing').length,
    failed: document.body.dataset.failed === '1',
  });
  window.__renderStats = stats;
  window.__charts = charts;   // probe handle: lets CDP verify the shared x-range
  window.__miniendFigure = figure;

  const s = stats();
  log('charts ' + s.charts + ' · sections ' + s.sections + ' · pages ' + s.pages +
      ' · spike markers ' + s.spikeMarkers + ' · event markers ' + s.eventMarkers +
      ' · band lines ' + s.bandLines, 'ok');
  console.log('RENDER READY ' + JSON.stringify(s));
} catch (err) {
  fatal(err && err.stack ? err.stack : String(err));
}
"""


# ---------------------------------------------------------------------------
# public API
# ---------------------------------------------------------------------------
def render_html(figure: dict, per_page: int = 1) -> str:
    """Whole HTML document (one string) for a `miniend.figure/1` spec."""
    if not isinstance(figure, dict):
        raise ValueError(f"figure is {type(figure).__name__}, expected object")
    panes = figure.get("panes")
    if not isinstance(panes, list) or not panes:
        raise ValueError("figure has no panes")

    pages = _pages(figure, per_page)
    if not pages:
        raise ValueError("figure has no pages")

    totals = figure.get("totals") or {}
    n_sections = len(panes)
    n_bands = sum(len(p.get("bands") or []) for p in panes)
    n_sessions = sum(len(p.get("series") or []) for p in panes)
    missing = figure.get("missing") or {}
    warnings = figure.get("warnings") or []

    blocks = []
    for page_no, idxs in enumerate(pages, start=1):
        rows = "".join(_section_html(panes[i], i) for i in idxs)
        blocks.append(f'  <div class="page" data-page="{page_no}">{rows}\n  </div>')
    page_blocks = "\n".join(blocks)

    warn_html = ""
    if warnings:
        warn_html = ("<details><summary>" + str(len(warnings)) + " payload warning(s)</summary><ul>"
                     + "".join(f"<li><code>{_esc(w)}</code></li>" for w in warnings)
                     + "</ul></details>")

    missing_txt = (f"missing events: {', '.join(missing.get('events') or []) or 'none'}"
                   f" · missing bands: {', '.join(missing.get('bands') or []) or 'none'}")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>miniend — all sections ({n_sections} sections / {n_sessions} panes)</title>
<!--
  GENERATED FILE -- do not edit; regenerate with
    python -m charttools.render --default --out charttools/pages/all_sections.html

  SIZE BUDGET (asserted by charttools/render.py, MAX_BYTES = 400 KB):
    the embedded figure is compact JSON; the vendored lightweight-charts module is
    imported, NOT inlined, so this page stays far under the budget.

  ARCHITECTURE:
    one SECTION per row (section + window_label + "N sessions"), a stack of
    per-session LWC panes inside it, pages from figure.pages as visible blocks.
    No CDN: every import is a ROOT-RELATIVE ABSOLUTE path under charttools/vendor/
    because scripts/ is the served root (charttools/serve.py).

  LAYERS: spike_minutes -> series markers, bands -> vertical line primitives,
  events -> per-family markers. A payload without a key renders a visible
  "MISSING in payload" note instead of an empty chart.
-->
<script type="importmap">
{json.dumps(IMPORT_MAP, indent=2)}
</script>
<style>{CSS}</style>
</head>
<body>
<header>
  <h1>All sections <span class="schema">— {_esc(figure.get("schema") or "miniend.figure/1")}</span></h1>
  <div class="totals">
    sections <b>{n_sections}</b> · pages <b>{len(pages)}</b> · session panes <b>{n_sessions}</b>
    · spikes <b>{totals.get("spikes", 0)}</b> · bands <b>{n_bands}</b>
  </div>
  <div class="totals">{_esc(missing_txt)}</div>
  <nav class="pager">
    <button id="prev" type="button">◀ prev</button>
    <span id="page-label">page 1 / {len(pages)}</span>
    <button id="next" type="button">next ▶</button>
  </nav>
</header>
<main id="sheets">
{page_blocks}
</main>
<div id="log"></div>
{warn_html}
<script type="application/json" id="figure">{_json_for_script(figure)}</script>
<script type="module">
{JS}
</script>
</body>
</html>
"""


def _serve_url(path: Path) -> str:
    """http URL for a written file when it lives under the served root."""
    try:
        rel = path.resolve().relative_to(SCRIPTS.resolve())
    except ValueError:
        return "file:///" + path.resolve().as_posix()
    return SERVE_BASE + rel.as_posix()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Render the global figure spec to a static "
                                             "multi-section HTML page.")
    ap.add_argument("--payload", action="append", metavar="PATH",
                    help="payload json (repeatable; default: the four section payloads)")
    ap.add_argument("--default", action="store_true",
                    help="the four section payloads shell.py already knows")
    ap.add_argument("--per-page", type=int, default=1, metavar="N",
                    help="SECTIONS per visible page block (default 1)")
    ap.add_argument("--out", metavar="PATH", default=DEFAULT_OUT,
                    help=f"output html (default {DEFAULT_OUT})")
    ap.add_argument("--open-hint", dest="open_hint", action="store_true",
                    help="print the http URL after writing")
    args = ap.parse_args(argv)

    paths = list(args.payload or shell.DEFAULT_PAYLOADS)
    try:
        figure = shell.build_figure(paths, per_page=max(1, int(args.per_page)))
    except (OSError, ValueError) as exc:
        # An unreadable payload is not an empty figure -- name it and fail.
        print(f"cannot build figure: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    if not figure.get("panes"):
        print("empty figure: zero panes built", file=sys.stderr)
        return 2

    try:
        doc = render_html(figure, per_page=args.per_page)
    except ValueError as exc:
        print(f"cannot render: {exc}", file=sys.stderr)
        return 2

    out = Path(args.out)
    if not out.is_absolute():
        out = (Path.cwd() / out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")

    nbytes = len(doc.encode("utf-8"))
    panes = len(figure["panes"])
    sections = panes
    bands = sum(len(p.get("bands") or []) for p in figure["panes"])

    if args.open_hint:
        print(f"open -> {_serve_url(out)}")
    print(f"RENDER OK {out} {nbytes} bytes panes={panes} sections={sections} bands={bands}")
    if nbytes > MAX_BYTES:
        print(f"BUDGET EXCEEDED: {nbytes} bytes > {MAX_BYTES} bytes", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
