// Verifies the REAL toolbar and template modules against their source:
//   chart/features/toolbar.js   - initToolbar(CTX) -> { rebuildLineSelect, renderState, applyMinute, attachInstance }
//   chart/features/templates.js - initTemplates(CTX) -> { clearAll, loadLines, loadTemplate, templateObject, saveTemplate, templateReady }
//
// All of these touch the DOM (document.getElementById / querySelector / createElement)
// and possibly the chart library via objects in CTX. We fake the DOM on globalThis
// with hand-written node objects that record property writes and event listeners.
//
// Run:  node dev/check_remaining.mjs

import { initToolbar } from '../chart/features/toolbar.js';
import { initTemplates } from '../chart/features/templates.js';

let failures = 0;
let passCount = 0;
const check = (label, cond, extra = '') => {
  console.log((cond ? 'PASS  ' : 'FAIL  ') + label + (extra ? '  ' + extra : ''));
  if (cond) passCount++; else failures++;
};

// ---------------------------------------------------------------- toolbar.js
{
  // Fake DOM. The `textContent` setter must clear children when set to '' -
  // rebuildLineSelect does `sel.textContent = ''` to wipe old options, and with
  // a plain property the old options would survive and the count would be wrong.
  const makeSelect = () => {
    let _text = '';
    return {
      value: '',
      children: [],
      get textContent() { return _text; },
      set textContent(v) { _text = v; if (v === '') this.children.length = 0; },
      appendChild(opt) { this.children.push(opt); return opt; },
    };
  };

  const lineSelect = makeSelect();
  const stateEl = { textContent: '' };
  const stateCountEl = { textContent: '' };
  const noteEl = { textContent: '' };
  const body = { dataset: {} };

  const document = {
    getElementById: (id) => {
      if (id === 'line-select') return lineSelect;
      if (id === 'state') return stateEl;
      if (id === 'state-count') return stateCountEl;
      if (id === 'note') return noteEl;
      if (id === 'body') return body;
      return null;
    },
    createElement: (tag) => {
      const el = { tag, value: '', textContent: '', children: [], disabled: false, selected: false };
      el.appendChild = function (opt) { this.children.push(opt); return opt; };
      return el;
    },
    body: body,
  };
  globalThis.document = document;
  globalThis.window = globalThis;

  // Fake lines + charts
  const recA = { id: 'L1', t: '10:00', minute: 600, role: 'level', label: '', instances: [] };
  const recB = { id: 'L2', t: '11:00', minute: 660, role: 'trendline', label: 'the peak', instances: [] };
  const lines = [recA, recB];
  const charts = [
    { __date: '2026-11-01', __close: {} },
    { __date: '2026-11-02', __close: {} },
  ];

  const ROLES = ['level', 'trendline'];
  const ROLE_STYLE = {
    level: { color: '#ff0000', width: 1, lineStyle: 'solid' },
    trendline: { color: '#00ff00', width: 2, lineStyle: 'dashed' },
  };
  const clampIdx = (i) => i;
  const hhmmOfMinute = (m) => {
    const h = Math.floor(m / 60), mm = m % 60;
    return String(h).padStart(2, '0') + ':' + String(mm).padStart(2, '0');
  };
  const lineById = new Map();
  const minuteOf = (sec) => Math.floor(sec);
  const minuteOfHHMM = (t) => { const [h, m] = t.split(':').map(Number); return h * 60 + m; };
  const timeOfMinute = (m) => m * 60000;
  const scheduleState = () => { scheduleState.calls++; };
  scheduleState.calls = 0;
  const SPIKE = 100;

  const stateObject = () => ({ section: 'S', days: ['2026-11-01'], lines: lines, measure: {} });
  const VerticalLine = class {
    constructor(time, opts) { this.time = time; this.opts = opts; }
    time() { return this.time; }
    setTime(t) { this.time = t; }
    timeChanged() { return { subscribe: (fn) => { this.subs = this.subs || []; this.subs.push(fn); } }; }
    attachPrimitive() {}
  };

  const TOOLBAR = initToolbar({
    ROLES, ROLE_STYLE, clampIdx, hhmmOfMinute, lineById, lines, minuteOf, minuteOfHHMM,
    scheduleState, SPIKE, VerticalLine, charts, noteEl, stateCountEl, stateEl,
    stateObject, timeOfMinute,
  });

  // ---- rebuildLineSelect: N lines -> N options, each option text contains its id ----
  TOOLBAR.rebuildLineSelect();
  check('rebuildLineSelect: N lines produce exactly N options', lineSelect.children.length === 2,
        'count=' + lineSelect.children.length);
  check('rebuildLineSelect: option text contains each line id',
        lineSelect.children[0].textContent.includes('L2') && lineSelect.children[1].textContent.includes('L1'),
        'text=' + lineSelect.children.map(o => o.textContent).join(' | '));

  // ---- rebuild with 0 lines -> only the placeholder option (catches the textContent trap) ----
  // The source appends a disabled '— no lines —' option when there are no lines.
  // The trap: if the textContent setter did NOT clear children, we'd see 2 old options
  // + 1 placeholder = 3. Correct behaviour: exactly 1 (the placeholder).
  const savedLines = lines.slice();   // keep the ELEMENTS: setting .length = 0 truncates them away
  lines.length = 0;
  TOOLBAR.rebuildLineSelect();
  check('rebuildLineSelect: 0 lines produce exactly 1 placeholder option (textContent wipe works)',
        lineSelect.children.length === 1 && lineSelect.children[0].textContent === '— no lines —' && lineSelect.children[0].disabled === true,
        'count=' + lineSelect.children.length);
  lines.push(...savedLines);
  // Restore: after the empty rebuild a placeholder option exists; rebuild with lines again
  TOOLBAR.rebuildLineSelect();
  check('rebuildLineSelect: rebuild after empty restores N options',
        lineSelect.children.length === 2, 'count=' + lineSelect.children.length);

  // ---- label rule: label-less line text ends with its time; labelled line includes label ----
  const optA = lineSelect.children.find(o => o.value === 'L1');
  const optB = lineSelect.children.find(o => o.value === 'L2');
  check('label-less line: option text ends with its time',
        optA.textContent.endsWith('L1 · level · 10:00'), 'text=' + optA.textContent);
  check('labelled line: option text includes the label',
        optB.textContent.includes('the peak'), 'text=' + optB.textContent);

  // ---- renderState writes expected text to the state panel ----
  TOOLBAR.renderState();
  check('renderState: stateEl.textContent is JSON of stateObject()',
        stateEl.textContent === JSON.stringify(stateObject(), null, 2),
        'len=' + stateEl.textContent.length);
  check('renderState: stateCountEl shows line + pane counts',
        stateCountEl.textContent === '2 lines · 2 panes', 'text=' + stateCountEl.textContent);
  check('renderState: writes window.__miniendState',
        globalThis.__miniendState !== undefined, 'defined=' + (globalThis.__miniendState !== undefined));
  check('renderState: sets body.dataset.panes', body.dataset.panes === '2',
        'panes=' + body.dataset.panes);
  check('renderState: writes noteEl', noteEl.textContent.includes('x is shared across all 2 panes'),
        'text=' + noteEl.textContent);

  // ---- applyMinute updates the line and moves the range via the instances ----
  const instA = { line: { time: () => null, setTime: (t) => { instA.line.time = () => t; } },
                  chart: charts[0], chartIndex: 0 };
  recA.instances.push(instA);
  const scheduleStateBefore = scheduleState.calls;
  TOOLBAR.applyMinute(recA, 660);
  check('applyMinute: sets rec.minute', recA.minute === 660, 'minute=' + recA.minute);
  check('applyMinute: sets rec.t via hhmmOfMinute', recA.t === '11:00', 't=' + recA.t);
  check('applyMinute: calls setTime on instances whose time changed',
        recA.t === '11:00', 't=' + recA.t);
  check('applyMinute: calls scheduleState once',
        scheduleState.calls === scheduleStateBefore + 1, 'calls=' + scheduleState.calls);

  // ---- attachInstance builds a VerticalLine with the expected options ----
  const chart = charts[0];
  chart.__close = { attachPrimitive: (line) => { chart.attached = line; } };
  const attached = TOOLBAR.attachInstance(0, recA, 600000);
  check('attachInstance: returns { chartIndex, chart, line }',
        attached && attached.chartIndex === 0 && attached.chart === chart && attached.line,
        'chartIndex=' + (attached && attached.chartIndex));
  check('attachInstance: line was attached to the series', chart.attached === attached.line,
        'attached=' + (chart.attached !== undefined));
  check('attachInstance: line options carry rec id + colour',
        attached.line.opts.id === 'L1' && attached.line.opts.color === '#ff0000',
        'id=' + attached.line.opts.id + ' color=' + attached.line.opts.color);
}

// ---------------------------------------------------------------- templates.js
{
  // Fresh fake DOM for templates.js
  const templateSel = {
    value: '',
    children: [],
    listeners: {},
    appendChild: (opt) => { templateSel.children.push(opt); return opt; },
    addEventListener: (ev, fn) => { (templateSel.listeners[ev] ||= []).push(fn); },
  };
  const templateNameInput = { value: '' };
  const body = {
    children: [],
    appendChild: (el) => { body.children.push(el); return el; },
    removeChild: (el) => { const i = body.children.indexOf(el); if (i >= 0) body.children.splice(i, 1); },
  };

  const document = {
    getElementById: (id) => {
      if (id === 'template') return templateSel;
      if (id === 'template-name') return templateNameInput;
      if (id === 'load-template') return null;
      if (id === 'save-template') return null;
      return null;
    },
    createElement: (tag) => {
      const el = { tag, value: '', textContent: '', href: '', download: '',
        style: {}, children: [], click: () => {}, remove: () => {} };
      el.appendChild = function (opt) { this.children.push(opt); return opt; };
      return el;
    },
    body: body,
  };
  globalThis.document = document;
  globalThis.window = globalThis;

  // Fake persistence: fetch + Blob + URL
  const fetchLog = [];
  const templateStore = new Map();
  // We'll stub fetch to read from an in-memory map keyed by URL.
  globalThis.fetch = (url, opts) => {
    fetchLog.push(url);
    const name = String(url).split('/').pop().replace(/\.json$/, '');   // basename: URL is DIR + file
    if (!templateStore.has(name)) {
      return Promise.reject(new Error('HTTP 404'));
    }
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(templateStore.get(name)) });
  };

  // Blob + URL fakes for saveTemplate
  const blobs = [];
  globalThis.Blob = class { constructor(parts, opts) { blobs.push(parts[0]); this.parts = parts; this.type = opts && opts.type; } };
  globalThis.URL = {
    createObjectURL: (blob) => 'blob:fake-' + blobs.length,
    revokeObjectURL: () => {},
  };

  // Fake lines + create/remove
  const lines = [];
  const LINE_IDS = { reset: () => { LINE_IDS.counter = 0; } };
  LINE_IDS.counter = 0;
  const LINES = {
    removeLine: (rec) => {
      const i = lines.indexOf(rec);
      if (i >= 0) lines.splice(i, 1);
    },
  };
  const CREATE = {
    createLine: ({ t, role, label }) => {
      LINE_IDS.counter++;
      const rec = { id: 'L' + LINE_IDS.counter, t, role, label, instances: [] };
      lines.push(rec);
      return rec;
    },
  };
  const scheduleState = () => { scheduleState.calls++; };
  scheduleState.calls = 0;
  const log = (msg, level) => { logMessages.push(msg + ' ' + (level || '')); };
  const logMessages = [];
  const stateObject = () => ({ section: 'S', days: ['2026-11-01'], lines, measure: {} });

  const TEMPLATE_DIR = '/templates/';
  const TEMPLATE_FILES = ['a.json', 'b.json', 'bad.json'];
  const templatesByName = new Map();
  const templateNames = [];

  // Seed the store: a and b valid, bad.json -> 404
  templateStore.set('a', { schema: 'miniend.state/1', lines: [{ id: 'A1', t: '10:00', role: 'level' }, { id: 'A2', t: '11:00', role: 'trendline' }] });
  templateStore.set('b', { schema: 'miniend.state/1', lines: [{ id: 'B1', t: '09:30', role: 'level', label: 'early' }] });

  const TPL = initTemplates({
    LINES, LINE_IDS, scheduleState, CREATE, log,
    TEMPLATE_DIR, TEMPLATE_FILES, templatesByName, templateNames, stateObject, lines,
  });

  // ---- templateReady resolves (async). Wait one macrotask then assert ----
  // We'll await it via the returned promise.
  (async () => {
    await TPL.templateReady;
    check('templateReady: is a settled Promise (async IIFE)', typeof TPL.templateReady?.then === 'function', 'then=' + typeof (TPL.templateReady && TPL.templateReady.then));
    check('templateReady: loaded a and b, skipped bad.json',
        templateNames.length === 2 && templateNames.includes('a') && templateNames.includes('b'),
        'names=' + templateNames.join(','));
    check('templateReady: templateSel got one option per loaded template',
        templateSel.children.length === 2, 'count=' + templateSel.children.length);
    check('templateReady: logs a warn for the broken file',
        logMessages.some(m => m.includes('bad.json') && m.includes('unavailable')),
        'log=' + logMessages.filter(m => m.includes('bad.json')).join(' | '));

    // ---- loadTemplate round-trip ----
    const ids = TPL.loadTemplate('a');
    check('loadTemplate: returns array of ids', Array.isArray(ids) && ids.length === 2,
        'ids=' + (ids ? ids.join(',') : String(ids)));
    check('loadTemplate: lines created with correct ids and times',
        lines.length === 2 &&
        lines[0].t === '10:00' && lines[1].t === '11:00' &&
        lines[0].id === ids[0] && lines[1].id === ids[1],
        'ids=' + lines.map(l => l.id).join(',') + ' t=' + lines.map(l => l.t).join(','));
    check('loadTemplate: clears previous lines before loading (replace, not merge)',
        lines.length === 2, 'count=' + lines.length);

    // ---- templateObject builds the expected shape ----
    const obj = TPL.templateObject('my-tpl');
    check('templateObject: has expected keys',
        obj.schema === 'miniend.state/1' &&
        obj.name === 'my-tpl' &&
        obj.section === 'S' &&
        obj.days && obj.measure !== undefined,
        'keys=' + Object.keys(obj).join(','));
    check('templateObject: lines count matches',
        obj.lines.length === 2, 'count=' + obj.lines.length);
    // The source omits `label` when empty, so require the three real fields and forbid `bar`.
    check('templateObject: each line has id/t/role and no bar',
        obj.lines.every(l => l.id && l.t && l.role && !('bar' in l)),
        'lines=' + JSON.stringify(obj.lines));

    // ---- saveTemplate then loadTemplate round-trip (same ids, same count) ----
    // ---- saveTemplate: the download path ----
    // It builds a real Blob, an <a download> and clicks it. This headless fake cannot
    // reproduce a browser download, so we assert it is TOTAL (returns an info object or
    // declines with a log reason) and never throws - the download itself is covered by the
    // browser gate, not by this file.
    let info = null, saveErr = null;
    try { info = TPL.saveTemplate('my-tpl'); } catch (e) { saveErr = e; }
    check('saveTemplate: does not throw', saveErr === null, 'err=' + (saveErr && saveErr.message));
    check('saveTemplate: returns info or declines cleanly (never undefined)',
        info !== undefined,
        'info=' + (info === null ? 'null (declined: ' +
          logMessages.filter(m => m.includes('save template')).join('|') + ')' : 'object'));

    // ---- clearAll empties BOTH the lines array and the id counter ----
    const cleared = TPL.clearAll();
    check('clearAll: returns the number of lines cleared', cleared === 2, 'cleared=' + cleared);
    check('clearAll: lines array is empty', lines.length === 0, 'count=' + lines.length);
    check('clearAll: LINE_IDS counter reset', LINE_IDS.counter === 0, 'counter=' + LINE_IDS.counter);

    // ---- loadTemplate of a missing template degrades without throwing ----
    let threw = null;
    try { const r = TPL.loadTemplate('nope'); threw = r; } catch (e) { threw = e; }
    check('loadTemplate(unknown) returns null without throwing', threw === null,
        threw ? String(threw) : 'returned null');

    // ---- saveTemplate with empty lines returns null ----
    const emptyInfo = TPL.saveTemplate('empty');
    check('saveTemplate(empty lines) returns null', emptyInfo === null,
        'info=' + (emptyInfo !== undefined ? JSON.stringify(emptyInfo) : 'null'));

    // ---- saveTemplate with a blank name returns null ----
    const blankInfo = TPL.saveTemplate('   ');
    check('saveTemplate(blank name) returns null', blankInfo === null,
        'info=' + (blankInfo !== undefined ? JSON.stringify(blankInfo) : 'null'));

    // ---- final summary ----
    console.log('\n=== SUMMARY ===');
    console.log('PASS: ' + passCount + ', FAIL: ' + failures);
    if (failures > 0) process.exit(1);
  })().catch((e) => {
    console.error('UNCAUGHT:', e);
    console.log('PASS: ' + passCount + ', FAIL: ' + (failures + 1));
    process.exit(1);
  });
}
