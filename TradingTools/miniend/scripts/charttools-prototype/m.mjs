
const logEl = document.getElementById('log');
const metaEl = document.getElementById('meta');
const noteEl = document.getElementById('note');
const h1El = document.querySelector('h1');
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

const LWC = await import('lightweight-charts');
let payload = JSON.parse(document.getElementById('payload').textContent);

// ---- templates: ONE schema for state and templates (miniend.state/1) ----------
// A template is a state file with a `name` and WITHOUT the runtime fields
// (generated_at_utc / saved_at_utc / measurements). Positions + roles + the measure
// spec only, never data: no closes, no volumes, no `bar` on a line. Keeping one
// schema means one parser and no drift -- whatever a template says, this page can
// produce, and a template can never describe something the tool cannot build.
const TEMPLATE_FILES = ['open_drive_1320.json', 'midday_peak.json', 'settlement_ramp.json'];
const TEMPLATE_DIR = './templates/';
const templatesByName = new Map();   // name -> validated spec, filled by templateReady
const templateNames = [];            // manifest order, only the files that loaded

// ---- ?section= : resolve WHICH payload this page draws -------------------------
// The page ships with the 1-230pm payload inlined (one artifact, no fetch needed on
// file://). Any OTHER section is fetched from the server by name. Every failure path
// (unknown name, file://, no server, non-200, bad JSON) is a WARN that keeps the inline
// payload: a URL parameter must never be able to kill the page. The resolved payload is
// what X0/X1/N/BASE, the panes, the title and the meta line are all computed from.
const SECTION_PAYLOADS = {
  '07-09am_open': '/07-09am_open/chart/0700_chart_payload.json',
  '1-230pm_open': '/1-230pm_open/chart/1230_chart_payload.json',
};
{
  const want = new URLSearchParams(location.search).get('section');
  if (want && want !== payload.section) {
    const url = SECTION_PAYLOADS[want];
    if (!url) {
      log('section: unknown "' + want + '" — keeping inline ' + payload.section +
          ' (known: ' + Object.keys(SECTION_PAYLOADS).join(', ') + ')', 'warn');
    } else if (location.protocol === 'file:') {
      log('section: ' + want + ' needs http (file:// cannot fetch) — keeping inline ' +
          payload.section, 'warn');
    } else {
      try {
        const res = await fetch(url, { cache: 'no-store' });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const next = await res.json();
        if (!next || !Array.isArray(next.series) || !Array.isArray(next.minutes)) {
          throw new Error('payload has no series/minutes');
        }
        payload = next;
        log('section: loaded ' + payload.section + ' · ' + payload.series.length +
            ' sessions from ' + url, 'ok');
      } catch (err) {
        log('section: ' + want + ' unavailable (' + ((err && err.message) || err) +
            ') — keeping inline ' + payload.section, 'warn');
      }
    }
  }
}

const X0 = payload.minutes[0];              // 780  -> 13:00 UTC (420 for 07-09am)
const X1 = payload.minutes[payload.minutes.length - 1];
const N = payload.minutes.length;            // 91 points
const idxOf = new Map(payload.minutes.map((m, i) => [m, i]));
// Synthetic, identical clock for every pane: index i -> the same timestamp in all 17 charts.
const BASE = Date.UTC(2026, 0, 1, 0, 0, 0) / 1000 + X0 * 60;
const timeAt = i => BASE + i * 60;
const hhmm = ms => new Date(ms).toISOString().slice(11, 16);

// ---- Step 5: the AVG pseudo-day ---------------------------------------------------
// The frozen payload contract has no top-level `average` key, so a section that wants a
// cross-session mean ships it as ONE synthetic series entry with date "AVG"
// (build_0700_payload.py appends it, last). A section whose payload predates that
// (1-230pm) gets the SAME mean computed here, so the menu can offer an AVG pane in every
// section with no branch: only the source of the numbers differs.
const AVG_DATE = 'AVG';
const realSeries = payload.series.filter(s => String(s.date) !== AVG_DATE);
function meanRounded(vals) {                       // per-minute mean, nulls skipped
  const ok = vals.filter(v => v !== null && v !== undefined);
  return ok.length ? ok.reduce((a, b) => a + b, 0) / ok.length : null;
}
function fallbackAvgSeries(rows) {                 // sections whose payload has no AVG row
  const close = [], volume = [];
  for (let i = 0; i < N; i++) {
    const c = meanRounded(rows.map(r => r.close[i]));
    const v = meanRounded(rows.map(r => r.volume[i]));
    close.push(c === null ? null : Math.round(c * 4) / 4);
    volume.push(v === null ? null : Math.round(v));
  }
  return { date: AVG_DATE, bars: close.filter(c => c !== null).length, close, volume, spike_minutes: [] };
}
const avgSeries = payload.series.find(s => String(s.date) === AVG_DATE) || fallbackAvgSeries(realSeries);

// EVERY pane resolves through this map, never through payload.series: addPane('AVG')
// has to work in the fallback case too, where the payload has no such row at all.
const paneByDate = new Map([...realSeries, avgSeries].map(s => [String(s.date), s]));

// ---- RATIO pseudo-day: the cross-day hour-slot spike-ratio chart (its own pane,
// never a price series -- ratios are not prices). Data arrives as the payload's
// top-level `ratio` block {minutes,max,median,min}; absent -> no menu entry.
const RATIO_DATE = 'RATIO';
const ratioBlock = (payload.ratio && Array.isArray(payload.ratio.max)) ? payload.ratio : null;
if (ratioBlock) {
  const rMin = Math.min(...ratioBlock.min), rMax = Math.max(...ratioBlock.max);
  paneByDate.set(RATIO_DATE, {
    date: RATIO_DATE, bars: ratioBlock.min.length, close: [], volume: [],
    spike_minutes: [], __ratio: true, __rmin: rMin, __rmax: rMax,
  });
}

const css = getComputedStyle(document.documentElement);
const v = (name, fb) => (css.getPropertyValue(name) || '').trim() || fb;
const ACCENT = v('--accent', '#2962ff');
const SPIKE = v('--spike', '#d98200');
const VOL = v('--vol', 'rgba(120,140,170,0.55)');
const GRID = v('--grid', 'rgba(130,145,165,0.2)');
const TXT = v('--muted', '#667085');

// ---- layer palette (ported from the read-only charttools/render.py) -------------
const BAND_COLOR = { tool: '#5b8cff', signal: '#12b76a', both: '#f79009', artifact: '#98a2b3', decay: '#7a5af8' };
const KIND_COLOR = { average: '#12b76a', large: '#f79009', unique: '#f04438' };
const FAMILY_SHAPE = { BOTH: 'circle', VOL_ONLY: 'square', PRICE_ONLY: 'arrowUp' };

const MIN = m => String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
const parseHHMM = s => {
  const p = String(s).split(':');
  const h = +p[0], m = +p[1];
  return Number.isFinite(h) && Number.isFinite(m) ? h * 60 + m : null;
};

// ---- pane-wide hover: the band lookup (charttools/state/band_lookup.json) ---------
// ONE fetch at load, cached in a Map keyed "HH:MM" on the 06:45 grid. Every pane that
// uses tipContent() reads it (AVG and real days alike); the RATIO pane routes to
// ratioTipContent() and is untouched. A missing or broken file is a WARN + a visible
// tooltip row -- never a dead page, never blank.
const BAND_LOOKUP_URL = './state/band_lookup.json';
const BAND_BIN_START = 6 * 60 + 45;      // 06:45 -- first bin of the lookup grid
const BAND_BIN_END = 9 * 60 + 9;         // 09:09 -- last bin (06:45 + 6*24)
let BAND_GRID = { start_min: BAND_BIN_START, end_min: BAND_BIN_END, bin_min: 6 };
function setBandGrid(g) {
  if (!g || typeof g !== 'object') return false;
  const ok = Number.isFinite(g.start_min) && Number.isFinite(g.end_min) && Number.isFinite(g.bin_min) && g.bin_min > 0 && g.end_min > g.start_min;
  if (!ok) return false;
  BAND_GRID = { start_min: g.start_min, end_min: g.end_min, bin_min: g.bin_min };
  return true;
}
if (typeof window !== 'undefined') window.__setBandGrid = setBandGrid;
const BAND_LOOKUP = new Map();           // "HH:MM" -> {shapes,pct,median_pts,up_pct,length_min}
let bandLookupState = 'pending';         // 'pending' | 'ok' | 'missing'
(async () => {
  try {
    const res = await fetch(BAND_LOOKUP_URL, { cache: 'no-store' });
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const data = await res.json();
    for (const [k, rec] of Object.entries(data || {})) {
      if (rec && typeof rec === 'object') BAND_LOOKUP.set(String(k), rec);
    }
    bandLookupState = 'ok';
    log('band lookup: ' + BAND_LOOKUP.size + ' bins from ' + BAND_LOOKUP_URL, 'ok');
  } catch (err) {
    bandLookupState = 'missing';
    log('band lookup: unavailable (' + ((err && err.message) || err) +
        ') — AVG hover shows MISSING', 'warn');
  }
})();

// ---- event / spike indexes: built ONCE from the RESOLVED payload -----------------
// date -> Map(minute -> [event,...]) and date -> Set(minute). `in_frame === false`
// and minutes outside the axis are dropped here so every consumer can trust a key.
// (One event per family+kind per minute: a family repeating on a minute is one dot.)
const eventsByDate = new Map();

const spikeByDate = new Map();
{
  for (const ev of (Array.isArray(payload.events) ? payload.events : [])) {
    if (!ev || ev.in_frame === false) continue;
    const minute = Number(ev.minute);
    if (!Number.isFinite(minute) || idxOf.get(minute) === undefined) continue;
    const key = String(ev.date);
    if (!eventsByDate.has(key)) eventsByDate.set(key, new Map());
    const bucket = eventsByDate.get(key);
    if (!bucket.has(minute)) bucket.set(minute, []);
    const list = bucket.get(minute);
    const famKind = (ev.family || '') + '|' + (ev.kind || '');
    if (!list.some(x => ((x.family || '') + '|' + (x.kind || '')) === famKind)) list.push(ev);
  }
  for (const s of payload.series) {
    const set = new Set();
    for (const m of (s.spike_minutes || [])) {
      const minute = Number(m);
      if (idxOf.get(minute) !== undefined) set.add(minute);
    }
    spikeByDate.set(String(s.date), set);
  }
}

// VerticalLine is needed by buildPane (band layer), and buildPane runs at load time,
// so this must resolve BEFORE the panes are built. Top-level await, module scope.
const { VerticalLine } = await import('./vendor/vertical-line.js');

const PANE_H = 150;
const panesEl = document.getElementById('panes');
// AVG had NO green/red event dots: it is a synthetic series, so eventsByDate
// has no 'AVG' key and buildPane drew nothing. Build one by keeping the kinds
// that at least 2 sessions agree on at that minute -- the same recurrence rule
// the AVG spike dots used, applied to events instead of volume.
const avgEvents = (() => {
  const byMin = new Map();
  for (const [date, bucket] of eventsByDate.entries()) {
    if (String(date) === AVG_DATE) continue;
    for (const [minute, list] of bucket.entries()) {
      for (const ev of list) {
        // 'large' IS kept here: it is not drawn as a dot (the marker push skips
        // it) but the hover chip must still be able to show orange. Dropping it
        // made AVG permanently green/red.
        const k = String(minute);
        if (!byMin.has(k)) byMin.set(k, new Map());
        const kinds = byMin.get(k);
        const key = (ev.family || '') + '|' + (ev.kind || '');
        kinds.set(key, (kinds.get(key) || 0) + 1);
      }
    }
  }
  const out = new Map();
  for (const [minute, kinds] of byMin.entries()) {
    const keep = [];
    for (const [key, n] of kinds.entries()) {
      if (n < 2) continue;                           // recurrence: >=2 sessions
      const [family, kind] = key.split('|');
      keep.push({ minute: Number(minute), family, kind });
    }
    if (keep.length) out.set(Number(minute), keep);
  }
  return out;
})();
eventsByDate.set(AVG_DATE, avgEvents);
// High-probability leg events (charttools/state/leg_events.json). A DIFFERENT
// set from payload.bands: those are published windows, these are the 6-min bins
// where a named structure starts in >=75% of sessions.
let LEG_EVENTS = [];
fetch('./state/leg_events.json')
  .then(r => r.ok ? r.json() : {events: []})
  .then(d => { LEG_EVENTS = d.events || []; drawLegEvents(); })   // safe if charts is still empty; the build calls it again
  .catch(() => { LEG_EVENTS = []; });
function drawLegEvents() {
  // `charts` holds the LIGHTWEIGHT CHARTS objects directly (charts.push(c)),
  // NOT {chart} wrappers. ch.chart.addLine threw and the catch swallowed it,
  // so zero lines were drawn and nothing was logged.
  // Keep AVG at index 0: addPane appends, so without this a new pane pushes
  // AVG down and the "fixed first pane" promise breaks.
  const _ai = charts.findIndex(c => c.__date === AVG_DATE);
  if (_ai > 0) {
    const _a = charts.splice(_ai, 1)[0];
    charts.unshift(_a);
    if (_a.__sectionEl && _a.__sectionEl.parentNode) {
      _a.__sectionEl.parentNode.insertBefore(
        _a.__sectionEl, _a.__sectionEl.parentNode.firstChild);
    }
  }

  let drawn = 0;
  for (const ch of charts) {
    // Revision 3.5: the leg lines are POPULATION statistics (13 bins where >=75%
    // of sessions had structure). They are not per-day facts, so they live only
    // on the AVG pane. Drawing them on every day made them read as "the same
    // lines everywhere", which is true but misleading.
    if (ch.__date !== AVG_DATE) { ch.__legCount = 0; continue; }
    if (ch.__legCount) { drawn += ch.__legCount; continue; }
    // `addLine` is NOT a Lightweight Charts method -- that is why nothing drew.
    // The band layer uses `new VerticalLine(...)` + series.attachPrimitive, and
    // buildPane keeps the series on chart.__close for exactly this. Copy it.
    const series = ch.__close;
    if (!series) { ch.__legCount = 0; continue; }
    let n = 0;
    for (const ev of LEG_EVENTS) {
      const i = ch.__idx ? ch.__idx.get(Number(ev.minute)) : undefined;
      if (i === undefined) continue;
      try {
        const ln = new VerticalLine(ch.__timeAt(i), {
          color: ev.colour, width: 2, lineStyle: 0, draggable: false,
          showLabel: true, labelText: String(ev.label || 'ANY'),
          labelTextColor: '#ffffff', labelBackgroundColor: ev.colour,
          tickVisible: false, hitTestTolerance: 0,
        });
        series.attachPrimitive(ln);
        n++;
      } catch (e) { console.warn('leg line failed at ' + ev.start + ': ' + e); }
    }
    ch.__legCount = n;
    drawn += n;
  }
  wireLegHover();
  // Only log a CHANGE: this runs once per pane add, so it printed the same
  // line 18 times and buried everything else in the log.
  const _sig = LEG_EVENTS.length + '->' + drawn;
  if (window.__legSig !== _sig) {
    window.__legSig = _sig;
    log('leg events: ' + LEG_EVENTS.length + ' -> ' + drawn + ' lines drawn', drawn ? 'ok' : 'bad');
  }
  return drawn;
}

// ---- leg-event hover box -------------------------------------------------
// Drawn ON THE CHART (not in the tooltip), only while the cursor is on a leg
// line. A DOM overlay is used rather than an ISeriesPrimitive: the vendored
// VerticalLine is 686 lines and has hitTestTolerance 0, so it cannot be
// hovered. Position comes from the series' own coordinate API, so it tracks
// pan/zoom.
let _legBox = null;
// Any layout change invalidates the box's page coordinates, and a box left over
// from another pane reads as "displayed with no line present" (Revision 3).
['scroll', 'resize'].forEach(ev =>
  window.addEventListener(ev, () => { if (typeof hideLegBox === 'function') hideLegBox(); }, true));
window.addEventListener('legpaneschanged', () => { if (typeof hideLegBox === 'function') hideLegBox(); });

function _shade(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.round(((n >> 16) & 255) * f), g = Math.round(((n >> 8) & 255) * f),
        b = Math.round((n & 255) * f);
  return `rgb(${r},${g},${b})`;
}

function hideLegBox() {
  if (_legBox) { _legBox.remove(); _legBox = null; }
}

function showLegBox(chart, ev) {
  hideLegBox();
  const series = chart.__close;
  const pane = chart.panes && chart.panes()[0];
  if (!series || !pane) return;
  const host = pane.getHTMLElement && pane.getHTMLElement();
  if (!host) return;
  if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
  const i0 = chart.__idx.get(Number(ev.minute));
  if (i0 === undefined) return;
  const len = Math.max(1, Math.round(ev.avg_len_min || 1));
  const i1 = chart.__idx.get(Number(ev.minute) + len);
  if (i1 === undefined) return;
  const t0 = chart.__timeAt(i0), t1 = chart.__timeAt(i1);
  // v5: timeToCoordinate is on the TIME SCALE, not the series (series has
  // only priceToCoordinate). Calling it on the series threw every time.
  const ts = chart.timeScale();
  const x0 = ts.timeToCoordinate(t0), x1 = ts.timeToCoordinate(t1);
  if (x0 === null || x1 === null) return;
  // vertical extent: the price at that minute +/- half the average move
  const px = chart.__closes ? chart.__closes[i0] : null;
  if (px === null || px === undefined) return;
  const half = (ev.avg_move_pts || 1) / 2;
  const yHi = series.priceToCoordinate(px + half), yLo = series.priceToCoordinate(px - half);
  if (yHi === null || yLo === null) return;
  const el = document.createElement('div');
  const left = Math.min(x0, x1), top = Math.min(yHi, yLo);
  el.style.cssText = [
    'position:absolute', `left:${left}px`, `top:${top}px`,
    `width:${Math.abs(x1 - x0)}px`,
    `border:1px solid ${ev.colour}`, `background:${_shade(ev.colour, 0.6)}`,
    'opacity:0.65', 'pointer-events:none',
  ].join(';');
  // The canvas stack sits above a z-index:4 child, so the box was drawn but
  // hidden. Append to the offset parent and stack it above the canvases.
  // Coordinates are PANE-relative, so the box must live in the pane. Appending
  // to offsetParent put it at the page origin (over the toolbar).
  // The canvas stack paints above any child of the pane, so the box goes on
  // <body> with PAGE coordinates -- nothing can cover it there.
  const hr = host.getBoundingClientRect();
  // Full height: the box runs from the top of the pane to the bottom, so it
  // reads as a BAND and is easy to see. The +/- half-move extent was 10px tall.
  el.style.position = 'absolute';
  el.style.left = (hr.left + Math.min(x0, x1)) + 'px';
  el.style.top = hr.top + 'px';
  el.style.height = hr.height + 'px';
  el.style.zIndex = '99999';
  document.body.appendChild(el);
  _legBox = el;
}

const charts = [];
// Wire the document-level hover once. Lives in a function and is called from
// drawLegEvents (which provably runs) -- as module-level code it never executed.
function wireLegHover() {
  if (window.__legMoveWired) return;
  window.__legMoveWired = true;
  document.addEventListener('mousemove', (e) => {
    if (!window.__leg) return;
    window.__leg.moves = (window.__leg.moves || 0) + 1;
    let hit = null, box = null;
    for (const ch of charts) {
      if (ch.__date !== AVG_DATE) continue;   // lines exist ONLY on AVG
      const host = ch.panes()[0].getHTMLElement();
      if (!host) continue;
      const r = host.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right ||
          e.clientY < r.top || e.clientY > r.bottom) continue;
      const t = ch.timeScale().coordinateToTime(e.clientX - r.left);
      if (t === null || t === undefined) continue;
      const cur = (typeof t === 'number') ? (t % 86400) / 60 : null;
      if (cur === null) continue;
      const ev = LEG_EVENTS.find(x => Math.abs(Number(x.minute) - cur) <= 1);
      if (ev) { hit = ev; box = ch; break; }
    }
    if (hit) showLegBox(box, hit); else hideLegBox();
  });
}

// Debug handle: `charts` and LEG_EVENTS are module-scoped and therefore
// invisible to the console, which made this layer unverifiable. window.__leg
// lets a probe read the real state.
window.__leg = {
  get charts() { return charts; },
  get events() { return LEG_EVENTS; },
  show: (i, ev) => showLegBox(charts[i], ev),
  hide: hideLegBox,
  moves: 0,
  at: (minute) => {
    const ev = LEG_EVENTS.find(e => Number(e.minute) === Number(minute));
    if (!ev) return 'no event at ' + minute;
    showLegBox(charts[0], ev);
    return __leg.box();
  },
  box: () => (_legBox ? _legBox.outerHTML.slice(0, 220) : null),
};
const syncing = { flag: false, last: null };

function chartOptions() {
  return {
    width: 600, height: PANE_H,  // explicit; fitAll() corrects width once all panes exist
    layout: { background: { color: 'transparent' }, textColor: TXT, fontSize: 9, attributionLogo: false },
    grid: { vertLines: { color: GRID }, horzLines: { color: GRID } },
    rightPriceScale: { borderColor: GRID, scaleMargins: { top: 0.10, bottom: 0.26 } },
    timeScale: {
      timeVisible: true, secondsVisible: false, borderColor: GRID,
      rightOffset: 0, barSpacing: 4, fixLeftEdge: true, fixRightEdge: true, lockVisibleTimeRangeOnResize: true,
      tickMarkFormatter: t => (typeof t === 'number' ? hhmm(t * 1000) : String(t)),
    },
    crosshair: { mode: 0, vertLine: { color: ACCENT, width: 1, labelBackgroundColor: ACCENT },
                 horzLine: { color: ACCENT, width: 1, labelBackgroundColor: ACCENT } },
    handleScroll: { mouseWheel: true, pressedMouseMove: true, horzTouchDrag: false, vertTouchDrag: false },
    handleScale: { axisPressedMouseMove: false, mouseWheel: false, pinch: false },
    localization: { timeFormatter: t => (typeof t === 'number' ? hhmm(t * 1000) : String(t)) },
  };
}

// ---- Step 3: hover tooltip -------------------------------------------------------
const tipEl = document.getElementById('tip');
function hideTip() { if (tipEl) tipEl.style.display = 'none'; }
function tipAdd(text, cls, swatch) {
  const d = document.createElement('div');
  if (cls) d.className = cls;
  if (swatch) {
    const i = document.createElement('i');
    i.className = 'tip-sw' + (swatch.square ? ' sq' : '') + (swatch.dashed ? ' dash' : '');
    i.style.borderColor = swatch.color;
    if (swatch.square) i.style.background = swatch.color;
    d.appendChild(i);
  }
  d.appendChild(document.createTextNode(text));
  tipEl.appendChild(d);
}
// Pane-wide: the band lookup rows for this minute's 6-minute bin (06:45 grid).
// Every pane that uses tipContent() gets them (AVG and real days); the RATIO pane
// never calls this -- it routes to ratioTipContent().
function bandTipRows(date, minute) {
  if (bandLookupState === 'missing') return ['band lookup MISSING (state/band_lookup.json)'];
  if (bandLookupState !== 'ok') return ['band lookup pending (state/band_lookup.json)'];
  if (!(minute >= BAND_GRID.start_min && minute <= BAND_GRID.end_min)) return [];
  const bin = BAND_GRID.start_min + BAND_GRID.bin_min * Math.floor((minute - BAND_GRID.start_min) / BAND_GRID.bin_min);
  const rec = BAND_LOOKUP.get(MIN(bin));
  if (!rec) return ['band lookup: no bin ' + MIN(bin)];
  const nullish = x => x === null || x === undefined;
  const dec = x => Number.isInteger(Number(x)) ? String(Number(x)) : Number(x).toFixed(1);
  const shapes = (rec.shapes && typeof rec.shapes === 'object') ? rec.shapes : null;
  const pct = (rec.pct && typeof rec.pct === 'object') ? rec.pct : null;
  const shapesText = shapes
    ? ['ANY', 'BOX', 'V'].map(k => {
        if (nullish(shapes[k])) return k + ' —';
        const p = (pct && !nullish(pct[k])) ? ' (' + Number(pct[k]).toFixed(1) + '%)' : '';
        return k + ' ' + shapes[k] + p;
      }).join(' · ')
    : '—';
  return [
    'shapes ' + shapesText,
    'median ' + (nullish(rec.median_pts) ? '—' : dec(rec.median_pts) + ' pts'),
    'length ' + (nullish(rec.length_min) ? '—' : dec(rec.length_min) + ' min'),
    'up ' + (nullish(rec.up_pct) ? '—' : Number(rec.up_pct).toFixed(1) + '%'),
  ];
}
function _legSourceFor(minute) {
  const ev = LEG_EVENTS.find(e => Math.abs(Number(e.minute) - Number(minute)) <= 1);
  return ev ? 'leg_events' : null;
}

function tipContent(date, minute) {
  const i = idxOf.get(minute);
  const sess = paneByDate.get(String(date));
  const rows = [];
  if (sess && i !== undefined) {
    const c = sess.close[i], vol = sess.volume[i];
    // Volume moved OUT of the dot layer and INTO the hover (2026-11-26): the
    // orange spike dots duplicated the volume bar, so the size class is now a
    // chip beside the value instead of a mark on the chart.
    // The chip encodes VOLUME, not event size. It replaces the orange spike
    // dots that used to sit below the bar: orange = this minute is a volume
    // spike (baseline-relative, the old dot rule), red = the session's biggest
    // volume, green = ordinary. Reading the event size class here was wrong --
    // 'large' is a different axis and only occurs at 3 minutes in 07-09am.
    const _spikes = sess.spike_minutes || [];
    const _isSpike = _spikes.indexOf(minute) !== -1;
    const _vols = (sess.volume || []).filter(v => v !== null && v !== undefined);
    const _vmax = _vols.length ? Math.max(..._vols) : null;
    const _v = sess.volume ? sess.volume[i] : null;
    let _chip = null;
    if (_isSpike) _chip = { color: '#f79009', square: true };        // orange
    else if (_v !== null && _v !== undefined && _vmax !== null && _v === _vmax)
      _chip = { color: '#f04438', square: true };                    // red
    else if (_v !== null && _v !== undefined)
      _chip = { color: '#12b76a', square: true };                    // green
    const chip0 = _chip;
    rows.push(['close ' + (c === null || c === undefined ? '—' : c) +
               ' · vol ' + (vol === null || vol === undefined ? '—' : vol), chip0]);
    // Coloured box on hover for a high-probability leg event at this minute.
    // +-1 minute, the SAME tolerance the band trigger uses. Exact equality here
    // meant the band drew but the row did not, so the length looked "missing".
    const _le = LEG_EVENTS.find(e => Math.abs(Number(e.minute) - Number(minute)) <= 1);
    if (_le) {
      const _box = { color: _le.colour, square: true };
      rows.push([`leg event ${_le.start} · avg ${_le.avg_len_min} min · ` +
                 `${_le.days}/${_le.n_sessions} (${(_le.rate * 100).toFixed(1)}%)`, _box]);
    }
  }
  // Every pane using tipContent(): the band lookup block (shapes+%, median pts,
  // length min, up %) -- appended after the close/vol row, before the "no event"
  // fallback. RATIO never reaches here.
  // `length` comes from a BAND or from the backfilled leg events. Two sources
  // for one word is how a report starts contradicting itself, so name it.
  for (const r of bandTipRows(date, minute)) {
    if (!Array.isArray(r)) {
      rows.push(String(r).replace(/^(length [\d.]+ min)$/, (m, g) =>
        g + ' · ' + (_legSourceFor(minute) || 'band')));
    } else rows.push(r);
  }
  const bucket = eventsByDate.get(String(date));
  for (const ev of ((bucket && bucket.get(minute)) || [])) {
    const bits = [ev.family, ev.kind];
    if (ev.mean_move_pts !== undefined) bits.push('mean ' + ev.mean_move_pts + ' pts');
    if (ev.max_move_pts !== undefined) bits.push('max ' + ev.max_move_pts + ' pts');
    if (ev.n_days !== undefined) bits.push(ev.n_days + ' days');
    if (ev.end) bits.push(MIN(minute) + '–' + ev.end);
    rows.push(bits.filter(Boolean).join(' · '));
  }
  const spikes = spikeByDate.get(String(date));
  if (spikes && spikes.has(minute)) rows.push('spike · x=' + payload.spike_rule.x + ' vs ' + payload.spike_rule.baseline);
  if (!rows.length) rows.push('no event on this minute');
  return { head: String(date) + ' · ' + MIN(minute), rows };
}
function renderTip(date, minute) {
  if (!tipEl) return '';
  const c = (String(date) === RATIO_DATE) ? ratioTipContent(Number(minute))
                                          : tipContent(date, Number(minute));
  tipEl.textContent = '';
  tipAdd(c.head, 'tip-h');
  for (const r of c.rows) {
    if (Array.isArray(r)) tipAdd(r[0], 'tip-row', r[1]);
    else tipAdd(r, 'tip-row');
  }
  return tipEl.innerText;
}
function onCrosshair(chart, param) {
  if (!param || param.time === undefined || !param.point || !chart.__el || !tipEl) { hideTip(); return; }
  const minute = X0 + Math.round((param.time - BASE) / 60);
  if (idxOf.get(minute) === undefined) { hideTip(); return; }
  renderTip(chart.__date, minute);
  const rect = chart.__el.getBoundingClientRect();
  const left = Math.min(rect.left + param.point.x + 14, window.innerWidth - 340);
  tipEl.style.left = Math.max(6, left) + 'px';
  tipEl.style.top = Math.max(6, rect.top + param.point.y + 14) + 'px';
  tipEl.style.display = 'block';
}
// pointer-free proof for the acceptance gate (same rendering path as hover)
window.__tipPreview = (date, minute) => { const txt = renderTip(date, minute); hideTip(); return txt; };

// RATIO hover: one box, all four values (max / median / min / band) for the minute.
function ratioTipContent(minute) {
  const i = idxOf.get(Number(minute));
  const rows = [];
  if (i !== undefined && ratioBlock) {
    const f = (x) => (x === null || x === undefined) ? '—' : Number(x).toFixed(3) + 'x';
    rows.push(['max ' + f(ratioBlock.max[i]), { color: '#0891b2' }],
              ['median ' + f(ratioBlock.median[i]), { color: '#22d3ee' }],
              ['min ' + f(ratioBlock.min[i]), { color: '#155e75', dashed: true }],
              ['band ' + f(ratioBlock.max[i]) + ' .. ' + f(ratioBlock.min[i]), { color: 'rgba(34,211,238,0.4)', square: true }]);
  }
  return { head: RATIO_DATE + ' · ' + hhmm(timeAt(i === undefined ? 0 : i) * 1000) + ' UTC', rows };
}

// ---- RATIO pane: max (dotted cyan) / median (solid cyan) / min (dotted dark)
// lines + the range BAND fill between max and min, the avgvol report's cross-day
// ratio panel, as its own selectable chart.
function buildRatioPane(session) {
  const section = document.createElement('section');
  section.className = 'pane';
  section.dataset.date = RATIO_DATE;
  const head = document.createElement('div');
  head.className = 'pane-head';
  const stats = [[RATIO_DATE + ' · spike ratio vs cross-day hour-slot', 'date'],
                 ['max ' + session.__rmax.toFixed(2) + 'x', 'fam-vol'],
                 ['min ' + session.__rmin.toFixed(2) + 'x', 'fam-both'],
                 ['rule x=' + (ratioBlock.spike_x || 2.0), null]];
  for (const [text, cls] of stats) {
    const span = document.createElement('span');
    if (cls) span.className = cls;
    span.textContent = text;
    head.appendChild(span);
  }
  const xBtn = document.createElement('button');
  xBtn.className = 'pane-x';
  xBtn.type = 'button'; xBtn.title = 'remove pane'; xBtn.textContent = '×';
  head.appendChild(xBtn);
  const chartEl = document.createElement('div');
  chartEl.className = 'chart';
  section.appendChild(head);
  section.appendChild(chartEl);
  panesEl.appendChild(section);
  panesEl.appendChild(document.createTextNode('\n'));

  const chart = LWC.createChart(chartEl, chartOptions());
  chart.__el = chartEl; chart.__head = head;
  chart.__date = RATIO_DATE; chart.__sectionEl = section;
  chart.__section = payload.section;

  const mk = (color, width, style) => chart.addSeries(LWC.LineSeries, {
    color, lineWidth: width, lineStyle: style, lastValueVisible: false,
    priceLineVisible: false, crosshairMarkerVisible: true,
    priceFormat: { type: 'price', precision: 2, minMove: 0.01 }, title: '',
  });
  const sMax = mk('#0891b2', 1.5, 2);      // dotted cyan (darker: visible on white)
  const sMed = mk('#22d3ee', 2, 0);        // solid cyan
  const sMin = mk('#155e75', 1, 2);        // dotted dark cyan (visible on white)
  // 4th element = the range BAND (max..min) as a filled area, like the old chart.
  const band = chart.addSeries(LWC.AreaSeries, {
    topColor: 'rgba(34,211,238,0.16)', bottomColor: 'rgba(34,211,238,0.16)',
    lineColor: 'rgba(34,211,238,0.25)', lineWidth: 1,
    priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false,
    priceFormat: { type: 'price', precision: 2, minMove: 0.01 }, title: '',
  });
  const data = (arr) => ratioBlock.minutes.map((m, i) =>
    (arr[i] === null || arr[i] === undefined) ? null : { time: timeAt(i), value: arr[i] }).filter(Boolean);
  const maxPts = data(ratioBlock.max), minPts = data(ratioBlock.min);
  sMax.setData(maxPts);
  sMed.setData(data(ratioBlock.median));
  sMin.setData(minPts);
  // band = max line + (max-min) stacked above it -> fills exactly max..min
  const minByTime = new Map(minPts.map(p => [p.time, p.value]));
  band.setData(maxPts.map(p => ({ time: p.time, value: p.value + (p.value - (minByTime.get(p.time) ?? p.value)) })));
  chart.__close = sMed;                    // line primitives attach to the median
  chart.__ratioSeries = [sMax, sMed, sMin, band];
  chart.subscribeCrosshairMove(param => onCrosshair(chart, param));
  // The leg box is driven by a DOM mousemove, NOT the crosshair: LWC's
  // crosshair callback did not fire, so the box never appeared. This reads the
  // x pixel straight off the event and asks the time scale what minute it is.
   // hover box
  return chart;
}

function buildPane(session, paneIndex) {
  if (String(session.date) === RATIO_DATE) return buildRatioPane(session);
  const section = document.createElement('section');
  section.className = 'pane';
  section.dataset.date = session.date;

  const head = document.createElement('div');
  head.className = 'pane-head';
  const closeVals = session.close.filter(x => x !== null);
  const lo = Math.min(...closeVals), hi = Math.max(...closeVals);
  const isAvg = String(session.date) === AVG_DATE;
  const stats = [
    // the AVG row is not a day: it names how many days it is the mean OF, and it
    // carries no spike claim (a mean of days never fired a spike).
    [isAvg ? AVG_DATE + ' · ' + realSeries.length + ' sessions' : session.date, 'date'],
    ['bars ' + session.bars, null],
  ];
  if (!isAvg) {
    const nSpk = session.spike_minutes.length;
    const spkCls = nSpk >= 20 ? 'spk-high' : (nSpk <= 5 ? 'spk-low' : 'spikes');
    stats.push(['spikes ' + nSpk, spkCls]);
    // per-family event totals for this day (BOTH / VOL_ONLY / PRICE_ONLY / UNIQUE)
    const famCount = { BOTH: 0, VOL_ONLY: 0, PRICE_ONLY: 0, UNIQUE: 0 };
    for (const ev of (eventsByDate.get(String(session.date)) || new Map()).values())
      for (const e of ev) {
        if (famCount[e.family] !== undefined) famCount[e.family]++;
        if (e.kind === 'unique') famCount.UNIQUE++;
      }
    stats.push(['BOTH ' + famCount.BOTH, 'fam-both'],
               ['VOL ' + famCount.VOL_ONLY, 'fam-vol'],
               ['PRICE ' + famCount.PRICE_ONLY, 'fam-price'],
               ['UNIQ ' + famCount.UNIQUE, 'fam-uniq']);
  }
  stats.push([lo.toFixed(2) + ' → ' + hi.toFixed(2), 'range']);
  for (const [text, cls] of stats) {
    const span = document.createElement('span');
    if (cls) span.className = cls;
    span.textContent = text;
    head.appendChild(span);
  }
  const xBtn = document.createElement('button');
  xBtn.className = 'pane-x';
  xBtn.type = 'button';
  xBtn.title = 'remove pane';
  xBtn.textContent = '×';
  head.appendChild(xBtn);          // LAST child: .range keeps the only auto margin
  const chartEl = document.createElement('div');
  chartEl.className = 'chart';
  section.appendChild(head);
  section.appendChild(chartEl);
  panesEl.appendChild(section);
  panesEl.appendChild(document.createTextNode('\n'));   // one pane per line in --dump-dom

  const chart = LWC.createChart(chartEl, chartOptions());
  chart.__el = chartEl;
  chart.__head = head;               // drag handle / × live here
  chart.__date = session.date;       // pane registry: the ONE identity used by every hook
  chart.__sectionEl = section;
  chart.__section = payload.section;

  const close = chart.addSeries(LWC.LineSeries, {
    color: ACCENT, lineWidth: 1.5, lastValueVisible: true, priceLineVisible: true,
    priceLineColor: ACCENT, priceLineStyle: 2, crosshairMarkerVisible: true,
    priceFormat: { type: 'price', precision: 2, minMove: 0.25 },
    title: '',
  });

  const volume = chart.addSeries(LWC.HistogramSeries, {
    priceFormat: { type: 'volume' }, priceScaleId: '', color: VOL, lastValueVisible: false,
    priceLineVisible: false,
  });
  volume.priceScale().applyOptions({ scaleMargins: { top: 0.60, bottom: 0 } });

  const lineData = [];
  const volData = [];
  for (let i = 0; i < N; i++) {
    const c = session.close[i];
    if (c === null) continue;                       // nulls are gaps, not bars
    const t = timeAt(i);
    lineData.push({ time: t, value: c });
    const vol = session.volume[i];
    if (vol !== null) volData.push({ time: t, value: vol, color: VOL });
  }
  close.setData(lineData);
  volume.setData(volData);

  // --- markers: spike dots (belowBar) + measured event dots (aboveBar) -------------
  // Layer ported from the read-only charttools/render.py: spike minutes were already
  // drawn; the payload's measured events[] add family-shaped / kind-coloured dots.
  const seenEv = new Set();
  const markers = [];
  let eventCount = 0;
  const evBucket = eventsByDate.get(String(session.date));
  if (evBucket) {
    for (const list of evBucket.values()) {
      for (const ev of list) {
        const i = idxOf.get(Number(ev.minute));
        if (i === undefined) continue;
        const key = ev.minute + '|' + (ev.family || '') + '|' + (ev.kind || '');
        if (seenEv.has(key)) continue;                 // one dot per family+kind per minute
        seenEv.add(key);
        // Orange 'large' class removed 2026-11-26: volume moved into the hover
        // chip, so only green (average) and red (unique) dots are drawn.
        if (ev.kind === 'large') continue;
        markers.push({
          time: timeAt(i), position: 'aboveBar',
          color: KIND_COLOR[ev.kind] || '#8f9db0',
          shape: FAMILY_SHAPE[ev.family] || 'circle', size: 1, text: '',
        });
        eventCount++;
      }
    }
  }
  markers.sort((a, b) => a.time - b.time);             // LWC requires ascending time
  if (LWC.createSeriesMarkers) {
    LWC.createSeriesMarkers(close, markers);
  } else if (typeof close.setMarkers === 'function') {
    close.setMarkers(markers);
  }
  chart.__spikeCount = markers.length - eventCount;
  chart.__eventCount = eventCount;

  // --- bands: two read-only delimiters per published window (render.py layer) ------
  let bandCount = 0;
  for (const band of (Array.isArray(payload.bands) ? payload.bands : [])) {
    const a = parseHHMM(band.start), z = parseHHMM(band.end);
    if (a === null || z === null) continue;
    for (const [minute, dashed] of [[a, false], [z, true]]) {
      const i = idxOf.get(minute);
      if (i === undefined) continue;
      try {
        const bl = new VerticalLine(timeAt(i), {
          color: BAND_COLOR[band.kind] || '#8f9db0', width: (band.width || 1), lineStyle: dashed ? 2 : 0,
          draggable: false, showLabel: !dashed, labelText: String(band.label || band.kind || 'band'),
          labelTextColor: '#ffffff', labelBackgroundColor: BAND_COLOR[band.kind] || '#8f9db0',
          tickVisible: false, hitTestTolerance: 0,
        });
        close.attachPrimitive(bl);
        bandCount++;
      } catch (err) { console.warn('band line failed at ' + MIN(minute) + ': ' + err); }
    }
  }
  chart.__bandCount = bandCount;
  chart.subscribeCrosshairMove(param => onCrosshair(chart, param));

  chart.__close = close;          // the vertical-line primitives attach here
  chart.__idx = idxOf;            // leg-event layer needs minute -> index
  chart.__closes = session.close;  // ... and the close array (indexed by bar) for the box's y extent
  chart.__timeAt = timeAt;
  return chart;
}

try {
  // Revision 3.5: AVG is the DEFAULT FIRST pane, built by construction.
  // The old runtime addPane(AVG) needed a scope that could see addPane, raced
  // the build and threw; putting avgSeries first in the list needs none of that.
  [avgSeries, ...realSeries].forEach((s, i) => {
    const c = buildPane(s, i);
    charts.push(c);
    window.dispatchEvent(new Event('legpaneschanged'));   // invalidate any box
    drawLegEvents();   // a pane added AFTER the build has no lines otherwise
    wirePane(c);
  });

  const FULL = { from: 0, to: N - 1 };

  // autoSize is off, so every pane is sized from the SAME width: the width of the
  // widest laid-out pane after the vertical scrollbar exists. Otherwise the panes
  // built before the scrollbar appears end up 16px wider and the shared x drifts.
  let fittedW = 0;
  function fitAll() {
    if (!charts.length) return;                       // every pane closed: nothing to size
    const w = Math.max(Math.round(charts[charts.length - 1].__el.clientWidth), 240);
    fittedW = w;
    for (const chart of charts) {
      if (typeof chart.resize === 'function') chart.resize(w, PANE_H, true);
      else chart.applyOptions({ width: w, height: PANE_H });
    }
  }
  fitAll();
  window.addEventListener('resize', fitAll);

  // Shared-x propagation.
  //
  // MEASURED (2026-11-16): LWC applies a visible-logical-range change inside a
  // requestAnimationFrame chain. In a real visible window that runs (122 frames per
  // 500ms) and this sync works -- probe_range9_real prints SYNC ALIGNED 4/4. Under
  // `--headless=new` rAF never fires (0-1 frames), so every deferred range change is
  // silently dropped and the sync LOOKS broken. It is not. Verify motion in a headed
  // window; headless is for imports/DOM/console only.
  //
  // The loop guard is deliberately minimal: ignore an echo whose endpoints already
  // match what we last pushed. No time-based suppression -- a suppression window
  // silently swallows a real second drag that lands inside it, and a tool that
  // ignores input is worse than one that echoes.
  let lastPushed = null;
  const sameRange = (a, b) =>
    !!a && !!b && Math.abs(a.from - b.from) < 1e-6 && Math.abs(a.to - b.to) < 1e-6;

  function applyRange(range) {
    lastPushed = { from: range.from, to: range.to };
    for (const c of charts) c.timeScale().setVisibleLogicalRange(range);
  }

  // One subscription per VISIBLE chart; attached at build time and for every pane
  // added later (addPane). A removed chart may still fire one last deferred event,
  // so the body is guarded twice: the chart must still be in `charts[]`, and any
  // throw is a WARN, never a dead page.
  function subscribeRange(chart) {
    chart.timeScale().subscribeVisibleLogicalRangeChange(range => {
      if (!range) return;
      try {
        if (!charts.includes(chart)) return;        // pane was removed
        if (sameRange(range, lastPushed)) return;   // our own echo, already applied
        applyRange(range);                          // a real user change -> follow it
      } catch (e) {
        log('sync: ' + ((e && e.message) || e), 'warn');
      }
    });
  }

  for (const c of charts) subscribeRange(c);

  // Arm only after first layout, so an early pane's late FULL resolution cannot
  // land on top of the user's first drag.
  requestAnimationFrame(() => requestAnimationFrame(() => applyRange(FULL)));

  document.getElementById('reset-x').addEventListener('click', () => applyRange(FULL));
  // R3: legend box toggle (replaces the old delimiter/marker/reference swatches)
  {
    const lg = document.getElementById('legendbox');
    const lgBtn = document.getElementById('legend-btn');
    const lgClose = document.getElementById('legend-close');
    if (lg && lgBtn && lgClose) {
      const show = () => { lg.hidden = false; };
      const hide = () => { lg.hidden = true; };
      lgBtn.addEventListener('click', () => { lg.hidden ? show() : hide(); });
      lgClose.addEventListener('click', hide);
      document.addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
    }
  }

  // ===============================================================================
  // VERTICAL LINES — N draggable lines with roles, one instance per pane.
  //
  // MEASURED (vendor vertical-line.js 1.0.1):
  //   VerticalLine.timeChanged() returns a Delegate, NOT a timestamp. Subscribe to
  //   it; never JSON.stringify it (circular). setTime(t) fires the delegate, so
  //     instance.timeChanged().subscribe(...)  ->  all other instances .setTime(t)
  //   is the entire cross-pane channel. No chart-level API is involved.
  //
  // GRAIN: the store is 1-minute bars, so a line lives at an integer minute-of-day.
  // A drag hands back an arbitrary UTC second (coordinateToTime); we snap it to the
  // nearest minute on the shared clock and push that. Sub-minute would claim a
  // precision the data does not have. D18: the snap target is ALWAYS the nearest
  // minute -- never a nearby extremum. A line that moves itself is lying about where
  // you put it.
  // ===============================================================================
  // VerticalLine is imported ONCE at module scope (above PANE_H) — the band layer in
  // buildPane needs it before any pane exists, so it must not be re-declared here.

  const ROLES = ['delimiter', 'marker', 'reference'];
  const ROLE_STYLE = {
    delimiter: { color: '#5b8cff', width: 2, lineStyle: 0 },   // solid blue
    marker:    { color: '#ff8f1f', width: 2, lineStyle: 0 },   // solid orange
    reference: { color: '#8f9db0', width: 1, lineStyle: 2 },   // dashed grey
  };

  const lines = [];                       // [{id, t:'HH:MM', minute, role, label, instances}]
  const lineById = new Map();
  let lineSeq = 0;
  let applying = 0;                       // >0 while we are pushing a time into instances

  const clampIdx = i => Math.max(0, Math.min(N - 1, i));
  const minuteOf = sec => X0 + clampIdx(Math.round((sec - BASE) / 60));   // UTC sec -> minute-of-day
  const timeOfMinute = m => { const i = idxOf.get(m); return i === undefined ? null : timeAt(i); };
  const hhmmOfMinute = m => String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
  const minuteOfHHMM = s => { const p = String(s).split(':'); return (+p[0]) * 60 + (+p[1]); };

  // D16 (LOCKED): every line carries its resolved bar {ts, close, volume} so the
  // state file is self-contained. Resolved from the payload's focus session — the
  // one pane this section is built around; all 17 panes share the same clock.
  const focusIdx = Math.max(0, payload.series.findIndex(s => s.date === payload.focus));
  const focusSession = payload.series[focusIdx];
  function barAt(minute) {
    const i = idxOf.get(minute);
    if (i === undefined) return null;
    const c = focusSession.close[i], v = focusSession.volume[i];
    if (c === null || c === undefined) return null;
    return { ts: focusSession.date + 'T' + hhmmOfMinute(minute) + ':00Z', close: c, volume: v };
  }

  // One redraw per animation frame, not one per pointer event: a drag fires
  // timeChanged on every pixel. Coalescing keeps 17 panes + the JSON panel at
  // frame rate instead of event rate.
  const stateEl = document.getElementById('state');
  const stateCountEl = document.getElementById('state-lines');
  let stateQueued = false;
  function scheduleState() {
    if (stateQueued) return;
    stateQueued = true;
    requestAnimationFrame(() => { stateQueued = false; renderState(); });
  }

  function stateObject() {
    const sorted = lines.slice().sort((a, b) => a.minute - b.minute || (a.id < b.id ? -1 : 1));
    const out = sorted.map(rec => {
      const o = { id: rec.id, t: rec.t, role: rec.role, label: rec.label, bar: barAt(rec.minute) };
      return o;
    });
    const delims = sorted.filter(l => l.role === 'delimiter');
    const marks = sorted.filter(l => l.role === 'marker');
    return {
      schema: 'miniend.state/1',
      generated_at_utc: new Date().toISOString().replace(/\.\d{3}Z$/, 'Z'),
      section: payload.section,
      // REAL days only: AVG is a derived comparison layer, not a session a state file
      // should ever claim to have measured.
      days: realSeries.map(s => s.date),
      lines: out,
      measure: {
        between: delims.slice(0, 2).map(l => l.id),
        peak: marks.length ? marks[0].id : null,
        unit: 'ticks',
      },
    };
  }

  // ---- toolbar line picker: LAST LINE ON TOP ---------------------------------
  // Rebuilt from lines[] (never from the DOM), so the picker cannot drift from the
  // store. Called synchronously by createLine/removeLine as well as from
  // renderState(), so a hook that adds a line and immediately reads the <select>
  // still sees it (rAF alone would not have fired yet).
  function rebuildLineSelect() {
    const sel = document.getElementById('line-select');
    if (!sel) return;
    const keep = sel.value;
    sel.textContent = '';
    const ordered = lines.slice().reverse();           // newest line at index 0
    for (const rec of ordered) {
      const opt = document.createElement('option');
      opt.value = rec.id;
      opt.textContent = rec.id + ' · ' + rec.role + ' · ' + rec.t + (rec.label ? ' · ' + rec.label : '');
      sel.appendChild(opt);
    }
    if (ordered.some(r => r.id === keep)) sel.value = keep;      // keep a live selection
    else if (ordered.length) sel.value = ordered[0].id;          // else the newest line
    else {
      const opt = document.createElement('option');
      opt.value = '';
      opt.textContent = '— no lines —';
      opt.disabled = true;
      opt.selected = true;
      sel.appendChild(opt);
    }
  }

  function renderState() {
    const s = stateObject();
    window.__miniendState = s;
    stateEl.textContent = JSON.stringify(s, null, 2);
    stateCountEl.textContent = lines.length + ' line' + (lines.length === 1 ? '' : 's') + ' · ' + charts.length + ' panes';
    rebuildLineSelect();
    document.body.dataset.panes = String(charts.length);
    if (noteEl) noteEl.textContent = 'x is shared across all ' + charts.length + ' panes · y is autoscaled per pane · spikes = ' + SPIKE;
  }

  // Push one canonical minute to every pane's instance of this line.
  function applyMinute(rec, minute) {
    rec.minute = minute;
    rec.t = hhmmOfMinute(minute);
    const t = timeOfMinute(minute);
    if (t === null) { scheduleState(); return; }
    applying++;
    try {
      for (const inst of rec.instances) {
        if (inst.line.time() !== t) inst.line.setTime(t);   // fires timeChanged -> guarded below
      }
    } finally {
      applying--;
    }
    scheduleState();
  }

  function attachInstance(chartIndex, rec, time) {
    const chart = charts[chartIndex];
    const series = chart.__close;
    if (!series || time === null) return null;
    const style = ROLE_STYLE[rec.role];
    const line = new VerticalLine(time, {
      id: rec.id,
      color: style.color,
      width: style.width,
      lineStyle: style.lineStyle,
      draggable: true,
      snap: 'exact',                 // our times are always exact bar times
      showLabel: true,
      tickVisible: true,
      hitTestTolerance: 6,
      labelTextColor: '#ffffff',
      labelBackgroundColor: style.color,
      labelFormatter: sec => hhmmOfMinute(minuteOf(sec)) + ' · ' + rec.id,
      badge: {
        text: rec.label ? rec.id + ' ' + rec.label : rec.id,
        color: '#ffffff', backgroundColor: style.color,
        horizontalAlign: 'right', verticalAlign: 'top', padding: 3, borderRadius: 3,
      },
    });
    series.attachPrimitive(line);

    // THE sync channel: a drag (or our own push) lands here. `applying` drops the
    // echoes we generated, so exactly one broadcast happens per user gesture.
    line.timeChanged().subscribe(sec => {
      if (applying) return;
      const m = minuteOf(sec);
      // canonicalise the dragged instance itself (a drag lands on a fractional pixel)
      if (line.time() !== timeOfMinute(m)) {
        applying++;
        try { line.setTime(timeOfMinute(m)); } finally { applying--; }
      }
      if (rec.minute !== m) applyMinute(rec, m);
      else scheduleState();
    });
    return { chartIndex, chart, line };
  }

  function createLine({ t, role, label }) {
    const minute = typeof t === 'number' ? X0 + clampIdx(t - X0) : minuteOfHHMM(t);
    const rec = {
      id: 'L' + (++lineSeq),
      t: hhmmOfMinute(minute),
      minute,
      role: ROLES.includes(role) ? role : 'delimiter',
      label: label || '',
      instances: [],
    };
    const time = timeOfMinute(rec.minute);
    for (let ci = 0; ci < charts.length; ci++) {
      const inst = attachInstance(ci, rec, time);
      if (inst) rec.instances.push(inst);
    }
    lines.push(rec);
    lineById.set(rec.id, rec);
    rebuildLineSelect();
    scheduleState();
    log('line ' + rec.id + ' ' + rec.role + ' @ ' + rec.t + ' on ' + rec.instances.length + '/' + charts.length + ' panes' +
        (rec.label ? ' · ' + rec.label : ''), 'ok');
    return rec;
  }

  function removeLine(rec) {
    const i = lines.indexOf(rec);
    if (i >= 0) lines.splice(i, 1);
    lineById.delete(rec.id);
    for (const inst of rec.instances) {
      try {
        inst.line.timeChanged().destroy();
        inst.chart.__close.detachPrimitive(inst.line);
      } catch (e) { /* already detached */ }
    }
    rec.instances = [];
    rebuildLineSelect();
    scheduleState();
  }

  // ---- template loading: REPLACE, never merge -------------------------------
  // Clearing first is the whole point: two lines on the same minute make "which
  // peak did you mean" unanswerable, so a load always starts from an empty store.
  function clearAll() {
    const n = lines.length;
    for (const rec of lines.slice()) removeLine(rec);
    lineSeq = 0;              // id space is free again -> a reload is reproducible
    scheduleState();
    return n;
  }

  function loadLines(lineSpecs) {
    const cleared = clearAll();
    const made = [];
    for (const spec of (lineSpecs || [])) {
      if (!spec || spec.t === undefined) continue;
      made.push(createLine({ t: spec.t, role: spec.role, label: spec.label }));
    }
    scheduleState();
    log('loadLines: replaced ' + cleared + ' line(s) -> ' + made.length + ' (' +
        made.map(r => r.id + '@' + r.t).join(', ') + ')', 'ok');
    return made.map(r => r.id);
  }

  const templateSel = document.getElementById('template');
  const templateNameInput = document.getElementById('template-name');

  // A template is positions + roles + measure spec. A `bar` on a line means data
  // leaked in -- that is a bug in the file, not something to load and hope about.
  function validateTemplate(spec) {
    if (!spec || typeof spec !== 'object') throw new Error('not an object');
    if (spec.schema !== 'miniend.state/1') throw new Error('schema ' + spec.schema);
    if (!Array.isArray(spec.lines) || !spec.lines.length) throw new Error('no lines');
    for (const l of spec.lines) {
      if (l && Object.prototype.hasOwnProperty.call(l, 'bar'))
        throw new Error('line ' + l.id + ' carries data (bar) — a template is positions only');
      if (!l || typeof l.t !== 'string' || !/^\d{2}:\d{2}$/.test(l.t))
        throw new Error('line ' + (l && l.id) + ' has no HH:MM t');
    }
    return spec;
  }

  async function fetchTemplate(file) {
    const res = await fetch(TEMPLATE_DIR + file, { cache: 'no-store' });
    if (!res.ok) throw new Error('HTTP ' + res.status);
    return validateTemplate(await res.json());
  }

  // ONE missing/broken file must never break the page: allSettled, log the loss,
  // carry on with the rest of the manifest.
  const templateReady = (async () => {
    const settled = await Promise.allSettled(TEMPLATE_FILES.map(fetchTemplate));
    settled.forEach((r, i) => {
      const file = TEMPLATE_FILES[i], name = file.replace(/\.json$/, '');
      if (r.status === 'fulfilled') {
        templatesByName.set(name, r.value);
        templateNames.push(name);
        if (templateSel) {
          const opt = document.createElement('option');
          opt.value = name;
          opt.textContent = name + ' · ' + r.value.lines.length + ' lines';
          templateSel.appendChild(opt);
        }
      } else {
        log('template ' + file + ' unavailable: ' + ((r.reason && r.reason.message) || r.reason), 'warn');
      }
    });
    log('templates: ' + templateNames.length + '/' + TEMPLATE_FILES.length + ' loaded · ' +
        (templateNames.join(', ') || 'none'), templateNames.length === TEMPLATE_FILES.length ? 'ok' : 'warn');
    return templateNames.slice();
  })();

  function loadTemplate(name) {
    const spec = templatesByName.get(name);
    if (!spec) {
      log('loadTemplate: unknown template ' + name + ' (available: ' + (templateNames.join(', ') || 'none') + ')', 'bad');
      return null;
    }
    const ids = loadLines(spec.lines);
    if (templateNameInput) templateNameInput.value = name;
    log('template ' + name + ' loaded -> ' + ids.join(', '), 'ok');
    return ids;
  }

  // Save-as-template = the live state MINUS every runtime field, plus a name.
  function templateObject(name) {
    const s = stateObject();
    return {
      schema: 'miniend.state/1',
      name: String(name),
      section: s.section,
      days: s.days,
      lines: s.lines.map(l => ({ id: l.id, t: l.t, role: l.role, label: l.label })),   // never `bar`
      measure: s.measure,
    };
  }

  function saveTemplate(rawName) {
    const name = String(rawName || '').trim().replace(/[^A-Za-z0-9._-]+/g, '_').replace(/^[_.-]+|[_.-]+$/g, '');
    if (!name) { log('save template: a name is required', 'bad'); return null; }
    if (!lines.length) { log('save template: the line set is empty, nothing to save', 'bad'); return null; }
    const text = JSON.stringify(templateObject(name), null, 2);
    // the same Blob + <a download> pattern save() uses, so it works with no server
    const blob = new Blob([text], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = name + '.json';
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 1000);
    const info = { name, file: name + '.json', chars: text.length, lines: lines.length, json: text };
    window.__lastTemplate = info;
    log('template downloaded ' + info.file + ' · ' + info.lines + ' lines · ' + info.chars + ' chars', 'ok');
    return info;
  }

  if (templateSel) templateSel.addEventListener('change', async () => {
    if (!templateSel.value) return;
    await templateReady;                    // the picker can be touched before the fetch lands
    loadTemplate(templateSel.value);
  });
  const loadTplBtn = document.getElementById('load-template');
  if (loadTplBtn) loadTplBtn.addEventListener('click', async () => {
    await templateReady;
    loadTemplate(templateSel.value || templateNames[0]);
  });
  const saveTplBtn = document.getElementById('save-template');
  if (saveTplBtn) saveTplBtn.addEventListener('click', () => saveTemplate(templateNameInput && templateNameInput.value));

  const roleSel = document.getElementById('role');
  document.getElementById('add-line').addEventListener('click', () => {
    // newest line gets placed at the middle minute, visibly on every pane
    createLine({ t: X0 + Math.round((N - 1) / 2), role: roleSel.value, label: '' });
  });
  // Remove = "the line picked in #line-select" (Remove last / Clear lines are gone;
  // clearAll() itself stays -- loadLines and __miniend.clear still need it).
  const lineSelectEl = document.getElementById('line-select');
  document.getElementById('remove-line').addEventListener('click', () => {
    const rec = lineById.get(lineSelectEl.value);
    if (!rec) { log('remove: no line selected', 'warn'); return; }
    removeLine(rec);
    log('removed ' + rec.id, 'ok');
  });
  if (lineSelectEl) lineSelectEl.addEventListener('change', scheduleState);

  // ===============================================================================
  // PANES ON DEMAND — add / remove / reorder.
  //
  // charts[] is the single ordered list of VISIBLE charts; the DOM order of #panes
  // must always equal it. Every chart carries __date / __sectionEl / __section, so a
  // pane can be identified without trusting an array index.
  // ===============================================================================
  function paneCheckbox(date) {
    return document.querySelector('#pane-list input[type="checkbox"][data-date="' + String(date) + '"]');
  }
  function setPaneChecked(date, on) {
    const box = paneCheckbox(date);
    if (box) box.checked = !!on;
  }
  function reindexInstances() {
    for (const rec of lines) {
      for (const inst of rec.instances) inst.chartIndex = charts.indexOf(inst.chart);
    }
  }

  // Every pane gets the same three interactions, whether it was built at load or
  // added later: × removes it, dragging its head reorders it, dblclick places a line.
  function wirePane(chart) {
    const head = chart.__head;
    const sectionEl = chart.__sectionEl;
    if (!head || !sectionEl) return;

    const xBtn = head.querySelector('.pane-x');
    if (xBtn) xBtn.addEventListener('click', ev => {
      ev.preventDefault();
      ev.stopPropagation();          // the head is also a drag handle: the × is a button, not a drag
      removePane(chart.__date);
    });

    head.draggable = true;
    head.addEventListener('dragstart', ev => {
      if (!ev.dataTransfer) return;
      ev.dataTransfer.setData('text/plain', chart.__date);
      ev.dataTransfer.effectAllowed = 'move';
      sectionEl.classList.add('dragging');
    });
    head.addEventListener('dragend', () => sectionEl.classList.remove('dragging'));
    head.addEventListener('dragover', ev => {
      ev.preventDefault();           // required: without it the drop never fires
      if (ev.dataTransfer) ev.dataTransfer.dropEffect = 'move';
    });
    head.addEventListener('drop', ev => {
      ev.preventDefault();
      const from = ev.dataTransfer ? ev.dataTransfer.getData('text/plain') : '';
      reorderPane(from, chart.__date);
    });

    // double-click a pane to place a line at that exact minute
    chart.__el.addEventListener('dblclick', ev => {
      try {
        const ts = chart.timeScale();
        const rect = chart.__el.getBoundingClientRect();
        const x = ev.clientX - rect.left - chart.priceScale('left').width();
        if (x < 0 || x > ts.width()) return;
        const sec = ts.coordinateToTime(x);
        if (sec === null) return;
        createLine({ t: minuteOf(sec), role: roleSel.value, label: '' });
      } catch (e) {
        log('dblclick: ' + ((e && e.message) || e), 'warn');
      }
    });
  }

  function addPane(date) {
    if (!date) return null;
    const existing = charts.find(c => c.__date === date);
    if (existing) return String(existing.__date);
    const session = paneByDate.get(String(date));
    if (!session) {
      log('addPane: no series for ' + date, 'warn');
      return null;
    }
    let chart;
    try {
      chart = buildPane(session, charts.length);     // appends its section to #panes
    } catch (e) {
      log('addPane ' + date + ': ' + ((e && e.message) || e), 'warn');
      return null;
    }
    charts.push(chart);
    // Insert the new section directly AFTER AVG rather than at the end, then
    // re-pin. Reordering AVG alone kept losing to the append; this way AVG is
    // never displaced in the first place.
    const _avgEl = (charts.find(c => c.__date === AVG_DATE) || {}).__sectionEl;
    if (_avgEl && _avgEl.parentNode && chart.__sectionEl) {
      _avgEl.parentNode.insertBefore(chart.__sectionEl, _avgEl.nextSibling);
    }
    drawLegEvents();
    // R4: newest pane goes to the top of the stack -- but NOT above AVG.
    // This used to insert at firstChild, which pushed AVG down on every add.
    if (chart.__sectionEl && chart.__sectionEl.parentNode === panesEl) {
      const _ref = (_avgEl && _avgEl.nextSibling) || panesEl.firstChild;
      panesEl.insertBefore(chart.__sectionEl, _ref);
    }
    wirePane(chart);
    // the new pane must carry every line that already exists
    for (const rec of lines) {
      const inst = attachInstance(charts.length - 1, rec, timeOfMinute(rec.minute));
      if (inst) rec.instances.push(inst);
    }
    subscribeRange(chart);
    fitAll();
    applyRange(lastPushed || FULL);
    setPaneChecked(date, true);
    scheduleState();
    log('pane added ' + date + ' (' + charts.length + ' visible)', 'ok');
    return String(chart.__date);
  }

  function removePane(date) {
    const i = charts.findIndex(c => c.__date === date);
    if (i < 0) {
      log('removePane: ' + date + ' is not visible', 'warn');
      return false;
    }
    const chart = charts[i];
    charts.splice(i, 1);                             // gone from charts[] first: sync handlers bail
    for (const rec of lines) {
      const keep = [];
      for (const inst of rec.instances) {
        if (inst.chart !== chart) { keep.push(inst); continue; }
        try { inst.line.timeChanged().destroy(); } catch (e) { /* already gone */ }
        try { chart.__close.detachPrimitive(inst.line); } catch (e) { /* already detached */ }
      }
      rec.instances = keep;
    }
    try { chart.remove(); } catch (e) { /* already removed */ }
    const el = chart.__sectionEl;
    if (el && el.parentNode) el.parentNode.removeChild(el);
    reindexInstances();
    fitAll();
    applyRange(lastPushed || FULL);
    setPaneChecked(date, false);
    scheduleState();
    log('pane removed ' + date + ' (' + charts.length + ' visible)', 'ok');
    return true;
  }

  function reorderPane(fromDate, toDate) {
    const from = charts.findIndex(c => c.__date === fromDate);
    const to = charts.findIndex(c => c.__date === toDate);
    if (from < 0 || to < 0 || from === to) return false;
    const [moved] = charts.splice(from, 1);
    charts.splice(to, 0, moved);
    // DOM: insert before whatever now sits after `moved`; append when it is last.
    const next = charts[to + 1];
    const fromEl = moved.__sectionEl;
    if (fromEl && panesEl.contains(fromEl)) {
      if (next && next.__sectionEl) panesEl.insertBefore(fromEl, next.__sectionEl);
      else panesEl.appendChild(fromEl);
    }
    reindexInstances();
    fitAll();
    applyRange(lastPushed || FULL);
    scheduleState();
    log('panes reordered: ' + charts.map(c => c.__date).join(' > '), 'ok');
    return true;
  }

  // ---- header menu: section switch + newest-first day checkboxes ---------------
  function buildPaneMenu() {
    const secSel = document.getElementById('section-select');
    if (secSel) {
      for (const name of Object.keys(SECTION_PAYLOADS)) {
        const opt = document.createElement('option');
        opt.value = name;
        opt.textContent = name;
        if (name === payload.section) opt.selected = true;
        secSel.appendChild(opt);
      }
      secSel.addEventListener('change', () => {
        const value = secSel.value;
        if (!value || value === payload.section) return;
        location.href = location.pathname + '?section=' + encodeURIComponent(value);
      });
    }
    const list = document.getElementById('pane-list');
    if (!list) return;
    // The AVG pseudo-day is the FIRST entry and starts unchecked: it is a comparison
    // layer over the days below it, so it reads as a header, not as a session.
    {
      const date = AVG_DATE;
      const label = document.createElement('label');
      const box = document.createElement('input');
      box.type = 'checkbox';
      box.dataset.date = date;
      box.checked = charts.some(c => c.__date === date);
      box.addEventListener('change', () => {
        if (box.checked) { if (!addPane(date)) box.checked = false; }
        else if (!removePane(date)) box.checked = true;
      });
      label.appendChild(box);
      label.appendChild(document.createTextNode(AVG_DATE + ' · ' + realSeries.length + ' sessions'));
      list.appendChild(label);
    }
    // RATIO pseudo-day: the cross-day spike-ratio chart, same pattern as AVG.
    if (ratioBlock) {
      const label = document.createElement('label');
      const box = document.createElement('input');
      box.type = 'checkbox';
      box.dataset.date = RATIO_DATE;
      box.checked = charts.some(c => c.__date === RATIO_DATE);
      box.addEventListener('change', () => {
        if (box.checked) { if (!addPane(RATIO_DATE)) box.checked = false; }
        else if (!removePane(RATIO_DATE)) box.checked = true;
      });
      label.appendChild(box);
      label.appendChild(document.createTextNode(RATIO_DATE + ' · spike ratio vs cross-day baseline'));
      list.appendChild(label);
    }
    // NEWEST FIRST is required (string sort descending is exact for YYYY-MM-DD).
    // realSeries, not payload.series: AVG is already the first entry above.
    const dates = realSeries.map(s => s.date).sort((a, b) => (a < b ? 1 : a > b ? -1 : 0));
    const byDate = new Map(realSeries.map(s => [s.date, s]));
    for (const date of dates) {
      const s = byDate.get(date) || {};
      const label = document.createElement('label');
      const box = document.createElement('input');
      box.type = 'checkbox';
      box.dataset.date = date;
      box.checked = charts.some(c => c.__date === date);
      box.addEventListener('change', () => {
        if (box.checked) { if (!addPane(date)) box.checked = false; }
        else if (!removePane(date)) box.checked = true;
      });
      label.appendChild(box);
      label.appendChild(document.createTextNode(date + ' (' + (s.bars || 0) + ', ' + ((s.spike_minutes || []).length) + ')'));
      list.appendChild(label);
    }
  }
  buildPaneMenu();

  // state panel chrome
  document.getElementById('hide-state').addEventListener('click', () => {
    document.getElementById('statewrap').hidden = !document.getElementById('statewrap').hidden;
  });
  document.getElementById('copy-state').addEventListener('click', () => {
    const txt = JSON.stringify(stateObject(), null, 2);
    if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {});
    log('state copied to clipboard (' + txt.length + ' chars)', 'ok');
  });

  // ---- save ----------------------------------------------------------------
  // Two paths, both must work (proven in Restructure 2.0/chart_test/file_write_test.html):
  //   1. POST http://127.0.0.1:8765/api/state -> charttools/state/state.json, no click
  //   2. on any failure (server not running, file://, CORS) -> Blob + a[download]
  // The server is optional, not required: double-clicking the page still saves.
  // Idempotent by construction: the same lines produce byte-identical JSON.
  let saveSeq = 0;
  function fileName() {
    const d = new Date().toISOString().slice(0, 10);
    return 'state_' + (payload.section || 'chart') + '_' + d + '.json';
  }

  async function save() {
    const s = stateObject();
    s.saved_at_utc = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z');
    const text = JSON.stringify(s, null, 2);
    const btn = document.getElementById('save-state');
    const label = btn ? btn.textContent : '';
    if (btn) btn.textContent = 'saving…';

    try {
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 2500);   // don't hang if nothing listens
      let res;
      try {
        res = await fetch('http://127.0.0.1:8765/api/state', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: text,
          signal: ctrl.signal,
        });
      } finally {
        clearTimeout(timer);
      }
      if (!res || !res.ok) throw new Error('HTTP ' + (res ? res.status : 'no response'));
      const info = await res.json().catch(() => ({}));
      log('saved (server) -> ' + (info.path || 'charttools/state/state.json') +
          ' · ' + text.length + ' chars', 'ok');
      if (btn) btn.textContent = 'saved ✓';
      window.__lastSave = { via: 'server', chars: text.length, at: s.saved_at_utc };
    } catch (err) {
      // Blob download fallback: works even when the page is opened from file://
      const blob = new Blob([text], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = fileName();
      a.style.display = 'none';
      document.body.appendChild(a);
      a.click();
      setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 1000);
      log('saved (download) ' + a.download + ' · ' + text.length + ' chars' +
          ' — server unreachable (' + (err && err.message ? err.message : 'no server') + ')', 'warn');
      if (btn) btn.textContent = 'downloaded ↓';
      window.__lastSave = { via: 'download', chars: text.length, at: s.saved_at_utc };
    }
    saveSeq++;
    setTimeout(() => { if (btn) btn.textContent = label; }, 1600);
    scheduleState();
  }
  const saveBtn = document.getElementById('save-state');
  if (saveBtn) saveBtn.addEventListener('click', save);
  // NOTE: attached to window.__miniend below -- that object is built after this block.

  // rAF frame counter: a 0-frame run means rAF never fired (headless/hidden), which
  // makes every motion assertion meaningless. The gate reads this, so it must exist.
  window.__rafCount = 0;
  (function rafLoop() { window.__rafCount++; requestAnimationFrame(rafLoop); })();

  // ---- test hooks: the gate is a READING of these, not a screenshot -------------
  window.__charts = charts;               // raw LWC handles, for driving real pointer events
  window.__chartState = () => ({
    charts: charts.length,
    raf: window.__rafCount || 0,
    lines: lines.map(l => ({ id: l.id, t: l.t, role: l.role, label: l.label })),
    ranges: charts.map(c => {
      const r = c.timeScale().getVisibleLogicalRange();
      return r ? r.from.toFixed(2) + '..' + r.to.toFixed(2) : null;
    }),
  });

  // per-pane clock reading for every line — the drift test reads this
  window.__lineSpread = () => lines.map(l => ({
    id: l.id,
    t: l.t,
    role: l.role,
    panes: l.instances.length,
    perPane: l.instances.map(i => hhmmOfMinute(minuteOf(i.line.time()))),
    xs: l.instances.map(i => (i.line.coordinate() === null ? null : +i.line.coordinate().toFixed(2))),
  }));

  window.__miniend = {
    state: stateObject,
    json: () => JSON.stringify(stateObject()),
    lines: () => lines.map(l => ({ id: l.id, t: l.t, role: l.role, label: l.label })),
    add: (t, role, label) => { const r = createLine({ t, role, label }); return { id: r.id, t: r.t }; },
    move: (id, t) => { const rec = lineById.get(id); if (!rec) return null; applyMinute(rec, typeof t === 'string' ? minuteOfHHMM(t) : t); return rec.t; },
    remove: id => { const rec = lineById.get(id); if (rec) { removeLine(rec); return true; } return false; },
    save,                                   // W6b: save() is exposed here, after __miniend exists
    lastSave: () => window.__lastSave || null,
    // templates (W7): a load REPLACES the line set, it never merges into it
    templates: () => templateNames.slice(),
    templatesReady: () => templateReady,
    loadTemplate,                           // name -> [ids] | null
    loadLines,                              // [{t, role, label}] -> [ids]
    clear: clearAll,
    saveTemplate,                           // name -> {name, file, chars, lines, json}
    templateJson: name => JSON.stringify(templateObject(name), null, 2),
    lastTemplate: () => window.__lastTemplate || null,
    // panes (Step 2): everything is keyed by date, never by index
    panes: () => charts.map(c => c.__date),
    paneOrder: () => charts.map(c => c.__date),   // reorder is visible here
    addPane,                                       // date -> date | null
    removePane,                                    // date -> bool
    layers: () => ({
      bands: charts.reduce((a, c) => a + (c.__bandCount || 0), 0),
      events: charts.reduce((a, c) => a + (c.__eventCount || 0), 0),
      spikes: charts.reduce((a, c) => a + (c.__spikeCount || 0), 0),
    }),
    events: (date, minute) => ((eventsByDate.get(String(date)) || new Map()).get(Number(minute)) || []),
    setPane: (date, on) => (on ? addPane(date) : removePane(date)),
    // Step 5: the AVG pseudo-day, readable without opening a pane
    avg: () => ({
      date: AVG_DATE,
      sessions: realSeries.length,
      hasEmitted: payload.series.some(s => String(s.date) === AVG_DATE),
    }),
    removeLine: id => {
      const rec = lineById.get(id);
      if (!rec) return false;
      removeLine(rec);
      return true;
    },
  };
  window.__paneCount = () => charts.length;

  renderState();
  log('lines armed: roles=' + ROLES.join('|') + ' · snap=1min · ' + charts.length + ' panes · dbl-click a pane to place, drag to move', 'ok');

  // size of the RESOLVED payload (the inline one is 1-230pm's; ?section= may swap it)
  let kb = 24.5;
  try { kb = new TextEncoder().encode(JSON.stringify(payload)).length / 1024; } catch (e) { /* keep default */ }
  document.title = payload.section + ' — spike chart · ' + charts.length + ' panes';
  if (h1El) h1El.textContent = payload.section + ' — spike chart · ' + charts.length + ' panes (independent y, shared x)';
  const w = payload.window;
  const metaHTML =
    '<b>' + payload.section + '</b>' +
    '<span class="sep">·</span>' + payload.instrument +
    '<span class="sep">·</span>window ' + w.utc[0] + '–' + w.utc[1] + ' UTC (' + w.minutes_of_day[0] + '–' + w.minutes_of_day[1] + ', ' + w.expected_bars + ' bars' + (w.half_open ? ', half-open' : '') + ')' +
    '<span class="sep">·</span><b>' + realSeries.length + '</b> sessions + AVG' +
    '<span class="sep">·</span>' + N + ' minute points each' +
    '<span class="sep">·</span>payload <b>' + kb.toFixed(1) + ' KB</b>' +
    '<span class="sep">·</span>spike rule x=' + payload.spike_rule.x +
    '<span class="sep">·</span>baseline: <b>' + payload.spike_rule.baseline + '</b>' +
    '<span class="sep">·</span>scope: ' + payload.spike_rule.scope;
  metaEl.innerHTML = metaHTML;
  const metaBottom = document.getElementById('meta-bottom');
  if (metaBottom) { metaBottom.innerHTML = metaHTML; metaBottom.hidden = false; }

  noteEl.textContent = 'x is shared across all ' + charts.length + ' panes · y is autoscaled per pane · spikes = ' + SPIKE;
  document.body.dataset.panes = String(charts.length);
  log('OK ' + charts.length + ' panes · ' + N + ' points each · ' + realSeries.length + ' sessions + AVG', 'ok');
  const widths = charts.map(c => Math.round(c.paneSize ? c.paneSize().width : 0));
  const heights = charts.map(c => Math.round(c.paneSize ? c.paneSize().height : 0));
  const totalMarkers = charts.reduce((a, c) => a + (c.__spikeCount || 0), 0);
  log('geometry: fit=' + fittedW + ' width=' + Math.min(...widths) + '..' + Math.max(...widths) +
      ' height=' + Math.min(...heights) + '..' + Math.max(...heights), 'ok');
  const totalEvents = charts.reduce((a, c) => a + (c.__eventCount || 0), 0);
  const totalBands = charts.reduce((a, c) => a + (c.__bandCount || 0), 0);
  if (!Array.isArray(payload.bands)) log('bands: MISSING in payload — no band layer (not a measured zero)', 'warn');
  if (!Array.isArray(payload.events)) log('events: MISSING in payload — no event dots (not a measured zero)', 'warn');
  drawLegEvents();   // panes exist now -- draw the leg-event lines
  log('layers: bands ' + totalBands + ' · event dots ' + totalEvents + ' · spike markers ' + totalMarkers + ' across ' + charts.length + ' panes', 'ok');
  log('LWC ' + LWC.version() + ' · payload ' + kb.toFixed(1) + ' KB', 'ok');
  console.log('PANES_READY ' + charts.length + ' markers ' + totalMarkers);

  // ?selftest=1 — prove the shared-x wiring end to end: move ONE pane's logical range
  // and assert every other pane followed. Without the param the page is inert.
  if (location.search.includes('selftest')) {
    const driver = charts[3];
    driver.timeScale().setVisibleLogicalRange({ from: 10, to: 40 });
    setTimeout(() => {
      const ranges = charts.map(c => c.timeScale().getVisibleLogicalRange());
      const aligned = ranges.every(r => r && Math.abs(r.from - 10) < 1e-3 && Math.abs(r.to - 40) < 1e-3);
      log('selftest x-sync: ' + (aligned ? 'ALIGNED 17/17' : 'DRIFT') + ' from=' +
          ranges.map(r => (r ? r.from.toFixed(2) : 'null')).join(','), aligned ? 'ok' : 'bad');
      console.log('SELFTEST ' + (aligned ? 'ALIGNED' : 'DRIFT'));
    }, 150);
  }

  // ?selftest=1 also proves the LINES layer end to end: create 2 delimiters + 1
  // marker, drive the exact code path a pointer drag takes, then read every pane's
  // clock for every line and assert they all agree. Prints LINES_OK <n> / LINES_DRIFT.
  // Timings sit after the x-sync assertion above so the two tests do not fight.
  if (location.search.includes('selftest')) {
    setTimeout(() => {
      applyRange(FULL);                       // every one of the 91 minutes visible in every pane
      const L1 = createLine({ t: '13:20', role: 'delimiter', label: 'leg start' });
      createLine({ t: '13:40', role: 'delimiter', label: 'leg end' });
      createLine({ t: '13:30', role: 'marker', label: 'peak' });

      // DRAG PATH: pointermove -> timeScale().coordinateToTime(x) -> line.setTime(raw).
      // x is deliberately fractional (logical 22.4) so the raw second is off-grid and
      // the 1-minute snap has to do real work.
      setTimeout(() => {
        const inst = L1.instances[6];
        const ts = inst.chart.timeScale();
        // x of the 13:22 bar, nudged 0.4 of a bar right: coordinateToTime then hands
        // back an OFF-GRID second, so the 1-minute snap has to do real work.
        const xBar = ts.timeToCoordinate(timeAt(idxOf.get(X0 + 22)));
        const x = xBar === null ? null : xBar + 0.4 * ts.options().barSpacing;
        const raw = x === null ? null : ts.coordinateToTime(x);
        if (raw === null) { log('selftest drag: no coordinate -> INVALID', 'bad'); window.__linesVerdict = 'LINES_DRIFT no-coordinate'; return; }
        window.__dragRaw = raw;
        inst.line.setTime(raw);                 // <- exactly what _onPointerMove does
        log('selftest drag: pane 6 x=' + x.toFixed(1) + ' raw=' + hhmm(raw * 1000) + ' -> snapped ' + L1.t, 'ok');
      }, 120);

      setTimeout(() => {
        const rows = window.__lineSpread();
        const bad = [];
        for (const r of rows) {
          const uniq = [...new Set(r.perPane)];
          if (r.panes !== charts.length) bad.push(r.id + ' instances=' + r.panes + '/' + charts.length);
          if (uniq.length !== 1) bad.push(r.id + ' clock=' + uniq.join('/'));
          const nulls = r.xs.filter(v => v === null).length;
          if (nulls) bad.push(r.id + ' null-coord=' + nulls);
          else {
            const spread = Math.max(...r.xs) - Math.min(...r.xs);
            if (spread > 0.51) bad.push(r.id + ' x-spread=' + spread.toFixed(2));
          }
        }
        const verdict = bad.length ? 'LINES_DRIFT ' + bad.join(' | ') : 'LINES_OK ' + charts.length;
        window.__linesVerdict = verdict;
        window.__linesRows = rows;
        log('selftest lines: ' + verdict + ' · ' + rows.map(r =>
          r.id + ' ' + r.role + ' ' + r.t + ' on ' + r.panes + ' panes, x=' + (r.xs[0] === null ? 'null' : r.xs[0])).join(' · '),
          bad.length ? 'bad' : 'ok');
        console.log(verdict);
        renderState();
      }, 900);
    }, 250);
  }
} catch (e) {
  fatal(e && e.stack ? e.stack : String(e));
}
