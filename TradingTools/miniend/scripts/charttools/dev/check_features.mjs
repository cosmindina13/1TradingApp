// Verifies the REAL extracted feature modules from chart/features/ against the
// behaviours described in their source:
//   lines.js   - removeLine()
//   create.js  - createLine()
//   save.js    - save() / fileName()
//
// The modules are DOM-free by design: they take plain objects and callbacks in CTX,
// so they can be driven entirely with fake arrays, Maps and spy functions (no browser,
// no jsdom). The only exception is save.js, which reaches into browser globals
// (document, fetch, Blob, URL, window, AbortController); we fake those on globalThis.
//
// Run:  node dev/check_features.mjs
import { initLines } from '../chart/features/lines.js';
import { initCreateLine } from '../chart/features/create.js';
import { initSave } from '../chart/features/save.js';
import { makeLineIds } from '../chart/core/ids.js';

let failures = 0;
let passCount = 0;
const check = (label, cond, extra = '') => {
  console.log((cond ? 'PASS  ' : 'FAIL  ') + label + (extra ? '  ' + extra : ''));
  if (cond) passCount++; else failures++;
};

// ---------------------------------------------------------------- lines.js
{
  // fake registry: an array + a Map that stay in sync, and two spies.
  const lines = [];
  const lineById = new Map();
  const rebuildLineSelect = () => { rebuildLineSelect.calls++; };
  const scheduleState = () => { scheduleState.calls++; };
  rebuildLineSelect.calls = 0;
  scheduleState.calls = 0;

  const { removeLine } = initLines({ lines, lineById, rebuildLineSelect, scheduleState });

  const makeRec = (id, nInstances = 2) => {
    const rec = { id, t: '10:00', minute: 600, role: 'level', label: 'a', instances: [] };
    for (let i = 0; i < nInstances; i++) {
      const line = { timeChanged: () => ({ destroy: () => {} }) };
      const chart = { __close: { detachPrimitive: () => {} } };
      rec.instances.push({ line, chart });
    }
    lines.push(rec);
    lineById.set(rec.id, rec);
    return rec;
  };

  const rec1 = makeRec('L1');
  const rec2 = makeRec('L2');
  check('setup: registry has 2 lines', lines.length === 2 && lineById.size === 2,
        'lines=' + lines.length + ' map=' + lineById.size);

  const beforeSelect = rebuildLineSelect.calls;
  const beforeSchedule = scheduleState.calls;
  removeLine(rec1);

  check('removeLine(existing) removes from array', lines.length === 1 && !lines.includes(rec1),
        'lines=' + lines.length);
  check('removeLine(existing) removes from Map', !lineById.has('L1') && lineById.size === 1,
        'map=' + lineById.size);
  check('removeLine(existing) fires rebuildLineSelect once',
        rebuildLineSelect.calls === beforeSelect + 1,
        'calls=' + rebuildLineSelect.calls);
  check('removeLine(existing) fires scheduleState once',
        scheduleState.calls === beforeSchedule + 1,
        'calls=' + scheduleState.calls);
  check('removeLine(existing) clears rec.instances', Array.isArray(rec1.instances) && rec1.instances.length === 0,
        'instances=' + rec1.instances.length);

  // second removal of the same rec: must not resurrect or double-fire the registry.
  // (The spies fire again by design — removeLine always refreshes; the registry must stay clean.)
  const afterSelect = rebuildLineSelect.calls;
  const afterSchedule = scheduleState.calls;
  removeLine(rec1);
  check('removeLine(existing) twice: array stays length 1 (no resurrection)', lines.length === 1,
        'lines=' + lines.length);
  check('removeLine(existing) twice: Map still missing L1', !lineById.has('L1'), 'map=' + lineById.size);
  check('removeLine(existing) twice: no second removal (id stays absent)',
        lineById.get('L1') === undefined && !lines.includes(rec1), 'ok');

  // unknown id (rec not in registry): array unchanged; Map deletion is a no-op.
  // The spies still fire (removeLine always refreshes), but the registry is untouched.
  const unknown = { id: 'L99', t: '11:00', minute: 660, role: 'level', label: '', instances: [] };
  const lenBefore = lines.length;
  const selBefore = rebuildLineSelect.calls;
  const schBefore = scheduleState.calls;
  removeLine(unknown);
  check('removeLine(unknown) leaves array length unchanged', lines.length === lenBefore,
        'lines=' + lines.length);
  check('removeLine(unknown) leaves Map size unchanged (L99 never added)', lineById.size === 1,
        'map=' + lineById.size);
  check('removeLine(unknown) does not add the unknown rec to the array', !lines.includes(unknown),
        'lines=' + lines.length);
}

// ---------------------------------------------------------------- create.js
{
  const lines = [];
  const lineById = new Map();
  const LINE_IDS = makeLineIds();
  const X0 = 0;
  const clampIdx = (v) => Math.max(0, Math.min(100, v));
  const minuteOfHHMM = (s) => { const [h, m] = String(s).split(':').map(Number); return h * 60 + m; };
  const hhmmOfMinute = (min) => String(Math.floor(min / 60)).padStart(2, '0') + ':' +
        String(min % 60).padStart(2, '0');
  const ROLES = ['level', 'trendline', 'delimiter'];
  const timeOfMinute = (min) => min;
  const charts = [{}, {}];
  const rebuildLineSelect = () => { rebuildLineSelect.calls++; };
  const scheduleState = () => { scheduleState.calls++; };
  rebuildLineSelect.calls = 0;
  scheduleState.calls = 0;
  const TOOLBAR = {
    attachInstance: (ci, rec, time) => ({ ci, rec, time }),
    rebuildLineSelect,
  };
  const logMessages = [];
  const log = (msg, level) => logMessages.push(msg + ' ' + (level || ''));

  const { createLine } = initCreateLine({
    X0, clampIdx, minuteOfHHMM, LINE_IDS, hhmmOfMinute, ROLES, timeOfMinute,
    charts, lines, lineById, scheduleState, log, TOOLBAR,
  });

  // number-t input path
  const r1 = createLine({ t: 10, role: 'level', label: 'A' });
  check('createLine adds exactly one entry to lines', lines.length === 1, 'lines=' + lines.length);
  check('createLine id comes from injected id source (L1)', r1.id === 'L1', 'id=' + r1.id);
  check('createLine stores record in Map by id', lineById.has('L1') && lineById.get('L1') === r1,
        'map=' + lineById.size);
  check('createLine fires rebuildLineSelect once', rebuildLineSelect.calls === 1,
        'calls=' + rebuildLineSelect.calls);
  check('createLine fires scheduleState once', scheduleState.calls === 1,
        'calls=' + scheduleState.calls);
  check('createLine attaches an instance per chart (2 panes)', r1.instances.length === 2,
        'instances=' + r1.instances.length);
  check('createLine normalises numeric t to a minute in window', r1.minute === 10,
        'minute=' + r1.minute);
  check('createLine keeps valid role', r1.role === 'level', 'role=' + r1.role);
  check('createLine logs an ok message', logMessages.some((m) => m.includes('L1') && m.includes('ok')),
        'log=' + logMessages.length);

  // second call -> different id (counter advances)
  const r2 = createLine({ t: 20, role: 'trendline', label: 'B' });
  check('createLine second call allocates a different id (L2)', r2.id === 'L2', 'id=' + r2.id);
  check('createLine second call: lines now has 2 entries', lines.length === 2, 'lines=' + lines.length);
  check('createLine second call: rebuildLineSelect fires again (total 2)',
        rebuildLineSelect.calls === 2, 'calls=' + rebuildLineSelect.calls);
  check('createLine second call: scheduleState fires again (total 2)',
        scheduleState.calls === 2, 'calls=' + scheduleState.calls);

  // invalid role falls back to 'delimiter'
  const r3 = createLine({ t: 30, role: 'bogus' });
  check('createLine falls back to delimiter for unknown role', r3.role === 'delimiter',
        'role=' + r3.role);
  check('createLine third call id is L3', r3.id === 'L3', 'id=' + r3.id);

  // string t path via minuteOfHHMM
  const r4 = createLine({ t: '10:15' });
  check('createLine string t (10:15) -> minute 615', r4.minute === 615, 'minute=' + r4.minute);
  check('createLine string t id is L4', r4.id === 'L4', 'id=' + r4.id);
}

// ---------------------------------------------------------------- save.js
// save.js touches browser globals: document, fetch, Blob, URL, window, AbortController.
// We fake the ones that matter (document, fetch, window, Blob, URL) so save() can run
// headless. Node natively provides AbortController, setTimeout/clearTimeout, JSON.
{
  // Fake document: getElementById returns a button-like object; body holds appended children.
  const button = {
    textContent: 'Save',
    addEventListener: () => {},
    click: () => {},
  };
  const body = { appended: [], appendChild: (el) => { body.appended.push(el); } };
  const document = {
    getElementById: (id) => (id === 'save-state' ? button : null),
    createElement: (tag) => ({ href: '', download: '', style: {}, click: () => {}, remove: () => {}, tagName: tag }),
    body,
  };
  const window = { __lastSave: null };
  const fetchCalls = [];
  const fetch = async (url, opts) => {
    fetchCalls.push({ url, body: opts && opts.body });
    throw new Error('no server'); // force the Blob download fallback path
  };
  const blobCalls = [];
  const Blob = class { constructor(parts, opts) { blobCalls.push({ parts, opts }); } };
  const URL = {
    createObjectURL: (blob) => { return 'blob:fake-' + blobCalls.length; },
    revokeObjectURL: () => {},
  };
  globalThis.document = document;
  globalThis.window = window;
  globalThis.fetch = fetch;
  globalThis.Blob = Blob;
  globalThis.URL = URL;

  const payload = { section: 'charttools', instrument: 'ES' };
  const stateObject = () => ({ section: payload.section, instrument: payload.instrument, lines: [] });
  const logMessages = [];
  const log = (msg) => logMessages.push(msg);
  let scheduleCalls = 0;
  const scheduleState = () => { scheduleCalls++; };

  const { save, fileName } = initSave({ payload, stateObject, log, scheduleState });

  // fileName uses the payload's section identity
  check('fileName() uses payload section', /charttools_/.test(fileName()) && /\.json$/.test(fileName()),
        'fileName=' + fileName());

  let threw = null;
  try {
    await save();
  } catch (e) {
    threw = e;
  }
  check('save() does not throw', threw === null, threw ? String(threw) : 'no throw');
  check('save() POSTed to the local server endpoint',
        fetchCalls.length === 1 && fetchCalls[0].url === 'http://127.0.0.1:8765/api/state',
        'fetches=' + fetchCalls.length);
  check('save() body is JSON of the state object',
        typeof fetchCalls[0].body === 'string' && fetchCalls[0].body.includes('"charttools"') &&
        fetchCalls[0].body.includes('"ES"'),
        'body has section+instrument=' + (fetchCalls[0].body ? fetchCalls[0].body.slice(0, 60) : 'none'));
  check('save() falls back to Blob download when server unreachable',
        blobCalls.length === 1, 'blobs=' + blobCalls.length);
  check('save() sets window.__lastSave via download path',
        window.__lastSave && window.__lastSave.via === 'download', 'lastSave=' + JSON.stringify(window.__lastSave));
  check('save() fires scheduleState exactly once', scheduleCalls === 1, 'calls=' + scheduleCalls);
  check('save() logs a warn (download) message',
        logMessages.some((m) => m.includes('download')), 'log=' + logMessages.length);
}

console.log('');
if (failures) { console.log('FAILED: ' + failures + ' check(s)'); process.exit(1); }
console.log('OK: features (lines + create + save) verified, ' + passCount + ' checks, 0 failures');
