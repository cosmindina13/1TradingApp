// Verifies the REAL pane-management modules against their source:
//   chart/panes/helpers.js  - initPaneHelpers() -> { setPaneChecked, reindexInstances }
//   chart/panes/manage.js   - initPaneManage()  -> { addPane, removePane, reorderPane }
//   chart/features/menu.js  - initMenu()        -> void (binds DOM, builds checkboxes)
//
// All three touch the DOM (document.getElementById / querySelector / createElement)
// and possibly the chart library via objects in CTX. We fake the DOM on globalThis
// with hand-written node objects that record property writes and event listeners.
//
// Run:  node dev/check_panes.mjs

import { initPaneHelpers } from '../chart/panes/helpers.js';
import { initPaneManage } from '../chart/panes/manage.js';
import { initMenu } from '../chart/features/menu.js';

let failures = 0;
let passCount = 0;
const check = (label, cond, extra = '') => {
  console.log((cond ? 'PASS  ' : 'FAIL  ') + label + (extra ? '  ' + extra : ''));
  if (cond) passCount++; else failures++;
};

// ---------------------------------------------------------------- helpers.js
{
  // Build a fake DOM: document.querySelector('#pane-list input[type="checkbox"][data-date="X"]')
  // must return the right checkbox node for a given date.
  const boxes = new Map(); // date -> fake checkbox element
  const makeBox = (date) => ({
    checked: false,
    dataset: { date: String(date) },
    listeners: {},
    addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); },
  });
  boxes.set('2026-11-01', makeBox('2026-11-01'));
  boxes.set('2026-11-02', makeBox('2026-11-02'));
  boxes.set('AVG', makeBox('AVG'));

  const document = {
    querySelector: (sel) => {
      // sel is of form: #pane-list input[type="checkbox"][data-date="DATE"]
      const m = sel.match(/\[data-date="([^"]+)"\]/);
      if (!m) return null;
      return boxes.get(m[1]) || null;
    },
  };
  globalThis.document = document;

  // Fake lines + charts
  const charts = [
    { __date: '2026-11-01', __sectionEl: {}, __close: {} },
    { __date: '2026-11-02', __sectionEl: {}, __close: {} },
    { __date: 'AVG', __sectionEl: {}, __close: {} },
  ];
  const recA = { id: 'L1', t: '10:00', minute: 600, role: 'level', label: '', instances: [] };
  const recB = { id: 'L2', t: '11:00', minute: 660, role: 'trendline', label: '', instances: [] };

  // Each rec has one instance per chart
  for (let i = 0; i < charts.length; i++) {
    const line = { timeChanged: () => ({ destroy: () => {} }) };
    recA.instances.push({ chart: charts[i], line, chartIndex: i });
    recB.instances.push({ chart: charts[i], line, chartIndex: i });
  }
  const lines = [recA, recB];

  const { setPaneChecked, reindexInstances } = initPaneHelpers({ lines, charts });

  // setPaneChecked('2026-11-01', true) -> that box.checked === true
  setPaneChecked('2026-11-01', true);
  check('setPaneChecked(date, true) sets checked=true', boxes.get('2026-11-01').checked === true,
        'checked=' + boxes.get('2026-11-01').checked);

  setPaneChecked('2026-11-01', false);
  check('setPaneChecked(date, false) sets checked=false', boxes.get('2026-11-01').checked === false,
        'checked=' + boxes.get('2026-11-01').checked);

  // setPaneChecked on a date with no box: must not throw
  let threw = null;
  try { setPaneChecked('9999-99-99', true); } catch (e) { threw = e; }
  check('setPaneChecked(unknown date) does not throw', threw === null,
        threw ? String(threw) : 'no throw');

  // reindexInstances: set all chartIndex to -1, then reindex, expect 0,1,2
  for (const rec of lines) for (const inst of rec.instances) inst.chartIndex = -1;
  reindexInstances();
  check('reindexInstances sets chartIndex=0 for first chart', recA.instances[0].chartIndex === 0,
        'idx=' + recA.instances[0].chartIndex);
  check('reindexInstances sets chartIndex=1 for second chart', recA.instances[1].chartIndex === 1,
        'idx=' + recA.instances[1].chartIndex);
  check('reindexInstances sets chartIndex=2 for third chart', recA.instances[2].chartIndex === 2,
        'idx=' + recA.instances[2].chartIndex);
  check('reindexInstances also reindexes recB', recB.instances[0].chartIndex === 0 &&
        recB.instances[1].chartIndex === 1 && recB.instances[2].chartIndex === 2,
        'idx=' + recB.instances.map(i => i.chartIndex).join(','));

  // remove a chart from charts[] and reindex: that instance gets chartIndex=-1
  charts.splice(1, 1); // remove '2026-11-02'
  reindexInstances();
  check('reindexInstances: removed chart gets chartIndex=-1',
        recA.instances[1].chartIndex === -1, 'idx=' + recA.instances[1].chartIndex);
  check('reindexInstances: remaining charts renumbered consecutively',
        recA.instances[0].chartIndex === 0 && recA.instances[2].chartIndex === 1,
        'idx=' + recA.instances.map(i => i.chartIndex).join(','));
}

// ---------------------------------------------------------------- manage.js
{
  // Fresh fake DOM for this section
  const boxes = new Map();
  const makeBox = (date) => ({
    checked: false,
    dataset: { date: String(date) },
    listeners: {},
    addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); },
  });
  boxes.set('2026-11-01', makeBox('2026-11-01'));
  boxes.set('2026-11-02', makeBox('2026-11-02'));
  boxes.set('AVG', makeBox('AVG'));
  boxes.set('2026-11-03', makeBox('2026-11-03'));

  // Fake panesEl: a container that tracks children
  const panesChildren = [];
  const panesEl = {
    children: panesChildren,
    firstChild: () => panesChildren[0] || null,
    contains: (el) => panesChildren.includes(el),
    insertBefore: (el, ref) => {
      // insert el before ref; if ref is null, append
      const idx = ref === null ? panesChildren.length : panesChildren.indexOf(ref);
      if (idx === -1) panesChildren.push(el);
      else panesChildren.splice(idx, 0, el);
    },
    appendChild: (el) => { panesChildren.push(el); return el; },
    removeChild: (el) => {
      const i = panesChildren.indexOf(el);
      if (i >= 0) panesChildren.splice(i, 1);
    },
  };

  const document = {
    querySelector: (sel) => {
      const m = sel.match(/\[data-date="([^"]+)"\]/);
      if (!m) return null;
      return boxes.get(m[1]) || null;
    },
  };
  globalThis.document = document;

  // Build fake charts. Each has __sectionEl with a parentNode that is panesEl.
  const makeSectionEl = (date) => {
    const el = { dataset: { date: String(date) }, parentNode: panesEl };
    return el;
  };

  const charts = [
    { __date: 'AVG', __sectionEl: makeSectionEl('AVG'), __section: {}, __close: {}, remove: () => {} },
    { __date: '2026-11-01', __sectionEl: makeSectionEl('2026-11-01'), __section: {}, __close: {}, remove: () => {} },
    { __date: '2026-11-02', __sectionEl: makeSectionEl('2026-11-02'), __section: {}, __close: {}, remove: () => {} },
  ];

  // Initialize panesChildren to match charts order
  panesChildren.push(charts[0].__sectionEl, charts[1].__sectionEl, charts[2].__sectionEl);

  // Fake lines
  const recA = { id: 'L1', t: '10:00', minute: 600, role: 'level', label: '', instances: [] };
  const recB = { id: 'L2', t: '11:00', minute: 660, role: 'trendline', label: '', instances: [] };

  for (const rec of [recA, recB]) {
    for (let i = 0; i < charts.length; i++) {
      const line = { timeChanged: () => ({ destroy: () => {} }) };
      rec.instances.push({ chart: charts[i], line, chartIndex: i });
    }
  }
  const lines = [recA, recB];

  // paneByDate: date -> session object
  const paneByDate = new Map([
    ['2026-11-01', { date: '2026-11-01', bars: 91, close: [], volume: [], spike_minutes: [] }],
    ['2026-11-02', { date: '2026-11-02', bars: 91, close: [], volume: [], spike_minutes: [] }],
    ['2026-11-03', { date: '2026-11-03', bars: 91, close: [], volume: [], spike_minutes: [] }],
    ['AVG', { date: 'AVG', bars: 91, close: [], volume: [], spike_minutes: [] }],
  ]);

  const logMessages = [];
  const log = (msg, level) => logMessages.push(msg + ' ' + (level || ''));

  const buildPane = (session, paneIndex) => {
    const el = makeSectionEl(session.date);
    const chart = {
      __date: session.date,
      __sectionEl: el,
      __section: {},
      __close: {},
      remove: () => {},
    };
    // append section to panesEl (simulates what the real buildPane does)
    panesEl.appendChild(el);
    return chart;
  };

  const drawLegEvents = () => { drawLegEvents.calls++; };
  drawLegEvents.calls = 0;

  const wirePane = (chart) => { wirePane.calls++; };
  wirePane.calls = 0;

  const timeOfMinute = (m) => m;

  const SYNC = {
    subscribeRange: (chart) => { SYNC.subscribed.push(chart); },
    applyRange: (r) => { SYNC.applied.push(r); },
    getLastPushed: () => SYNC.lastPushed,
  };
  SYNC.subscribed = [];
  SYNC.applied = [];
  SYNC.lastPushed = null;

  const fitAll = () => { fitAll.calls++; };
  fitAll.calls = 0;

  const FULL = { from: 0, to: 90 };

  const scheduleState = () => { scheduleState.calls++; };
  scheduleState.calls = 0;

  const TOOLBAR = {
    attachInstance: (ci, rec, time) => ({
      chartIndex: ci,
      chart: charts[charts.length - 1], // will be set after push
      line: { timeChanged: () => ({ destroy: () => {} }) },
    }),
  };

  // PANE_HELPERS: we use the real one from helpers.js (already defined in the block above)
  // but we need a fresh instance with the current charts/lines
  const PANE_HELPERS = initPaneHelpers({ lines, charts });

  const { addPane, removePane, reorderPane } = initPaneManage({
    charts, paneByDate, log, buildPane, AVG_DATE: 'AVG', drawLegEvents, panesEl, wirePane,
    lines, TOOLBAR, timeOfMinute, SYNC, fitAll, FULL, PANE_HELPERS, scheduleState,
  });

  // ---- addPane: add '2026-11-03' ----
  const countBefore = charts.length;
  const result = addPane('2026-11-03');
  const countAfter = charts.length;

  check('addPane returns the date string', result === '2026-11-03', 'result=' + result);
  check('addPane appends exactly one pane', countAfter === countBefore + 1,
        'before=' + countBefore + ' after=' + countAfter);
  check('addPane: new chart is in charts[]', charts.some(c => c.__date === '2026-11-03'),
        'dates=' + charts.map(c => c.__date).join(','));
  check('addPane: new chart is in panesEl', panesChildren.includes(charts.find(c => c.__date === '2026-11-03').__sectionEl),
        'panesEl=' + panesChildren.length);
  check('addPane: calls wirePane once', wirePane.calls === 1, 'calls=' + wirePane.calls);
  check('addPane: calls drawLegEvents once', drawLegEvents.calls === 1, 'calls=' + drawLegEvents.calls);
  check('addPane: calls fitAll once', fitAll.calls === 1, 'calls=' + fitAll.calls);
  check('addPane: calls scheduleState once', scheduleState.calls === 1, 'calls=' + scheduleState.calls);
  check('addPane: SYNC.subscribeRange called for new chart',
        SYNC.subscribed.length === 1 && SYNC.subscribed[0].__date === '2026-11-03',
        'subscribed=' + SYNC.subscribed.map(c => c.__date).join(','));
  check('addPane: new pane has instances for all lines',
        recA.instances.length === 4 && recB.instances.length === 4,
        'recA=' + recA.instances.length + ' recB=' + recB.instances.length);
  check('addPane: checkbox for new date is checked', boxes.get('2026-11-03').checked === true,
        'checked=' + boxes.get('2026-11-03').checked);
  check('addPane: logs "pane added"',
        logMessages.some(m => m.includes('pane added') && m.includes('2026-11-03')),
        'log=' + logMessages.filter(m => m.includes('pane added')).join(' | '));

  // ---- addPane duplicate: returning existing date, no new pane ----
  const countBeforeDup = charts.length;
  const resultDup = addPane('2026-11-03');
  check('addPane(existing) returns the date without adding a new pane',
        resultDup === '2026-11-03' && charts.length === countBeforeDup,
        'result=' + resultDup + ' count=' + charts.length);

  // ---- addPane: unknown date (not in paneByDate) ----
  const countBeforeUnknown = charts.length;
  const resultUnknown = addPane('9999-99-99');
  check('addPane(unknown date) returns null and adds nothing',
        resultUnknown === null && charts.length === countBeforeUnknown,
        'result=' + resultUnknown + ' count=' + charts.length);
  check('addPane(unknown date) logs a warn',
        logMessages.some(m => m.includes('no series') && m.includes('9999-99-99')),
        'log=' + logMessages.filter(m => m.includes('no series')).join(' | '));

  // ---- removePane: remove '2026-11-01' ----
  // Capture the element BEFORE removal. Once removePane has run the chart is gone from
  // charts[], so a later charts.find(...) is undefined and reading .__sectionEl throws.
  const removedEl = charts.find(c => c.__date === '2026-11-01').__sectionEl;
  const countBeforeRemove = charts.length;
  const removed = removePane('2026-11-01');
  const countAfterRemove = charts.length;

  check('removePane returns true for existing pane', removed === true, 'removed=' + removed);
  check('removePane removes exactly one pane', countAfterRemove === countBeforeRemove - 1,
        'before=' + countBeforeRemove + ' after=' + countAfterRemove);
  check('removePane: chart no longer in charts[]', !charts.some(c => c.__date === '2026-11-01'),
        'dates=' + charts.map(c => c.__date).join(','));
  check('removePane: sectionEl removed from panesEl',
        !panesChildren.includes(removedEl),
        'panesEl=' + panesChildren.length);
  check('removePane: instances of removed chart are dropped from recs',
        recA.instances.every(inst => inst.chart.__date !== '2026-11-01') &&
        recB.instances.every(inst => inst.chart.__date !== '2026-11-01'),
        'recA=' + recA.instances.length + ' recB=' + recB.instances.length);
  check('removePane: remaining instances preserved in order',
        recA.instances.length === 3 && recB.instances.length === 3,
        'recA=' + recA.instances.length + ' recB=' + recB.instances.length);
  check('removePane: calls fitAll once', fitAll.calls === 2, 'calls=' + fitAll.calls);
  check('removePane: calls scheduleState once (total 2)', scheduleState.calls === 2, 'calls=' + scheduleState.calls);
  check('removePane: checkbox for removed date unchecked',
        boxes.get('2026-11-01').checked === false,
        'checked=' + boxes.get('2026-11-01').checked);
  check('removePane: logs "pane removed"',
        logMessages.some(m => m.includes('pane removed') && m.includes('2026-11-01')),
        'log=' + logMessages.filter(m => m.includes('pane removed')).join(' | '));

  // ---- removePane: unknown date ----
  const countBeforeUnknown2 = charts.length;
  const removedUnknown = removePane('9999-99-99');
  check('removePane(unknown) returns false', removedUnknown === false, 'removed=' + removedUnknown);
  check('removePane(unknown) does not change charts[] length',
        charts.length === countBeforeUnknown2, 'count=' + charts.length);
  check('removePane(unknown) logs a warn',
        logMessages.some(m => m.includes('is not visible') && m.includes('9999-99-99')),
        'log=' + logMessages.filter(m => m.includes('is not visible')).join(' | '));

  // ---- reorderPane: move '2026-11-02' before 'AVG' (to index 0) ----
  // Current order: AVG, 2026-11-02, 2026-11-03
  const orderBefore = charts.map(c => c.__date);
  const reorderResult = reorderPane('2026-11-02', 'AVG');
  const orderAfter = charts.map(c => c.__date);

  check('reorderPane returns true for valid move', reorderResult === true, 'result=' + reorderResult);
  check('reorderPane: total count preserved', charts.length === countAfterRemove,
        'count=' + charts.length);
  check('reorderPane: moved pane is now first', orderAfter[0] === '2026-11-02',
        'order=' + orderAfter.join(','));
  check('reorderPane: no duplicate, no loss',
        orderAfter.length === 3 && orderAfter.includes('AVG') && orderAfter.includes('2026-11-03'),
        'order=' + orderAfter.join(','));
  check('reorderPane: calls fitAll once (total 3)', fitAll.calls === 3, 'calls=' + fitAll.calls);
  check('reorderPane: calls scheduleState once (total 3)', scheduleState.calls === 3, 'calls=' + scheduleState.calls);
  check('reorderPane: logs "panes reordered"',
        logMessages.some(m => m.includes('panes reordered')),
        'log=' + logMessages.filter(m => m.includes('panes reordered')).join(' | '));
  // The real invariant: every instance's chartIndex equals its chart's position in charts[].
  // instances[] keeps insertion order, so comparing chartIndex to the array index is wrong.
  check('reorderPane: reindexInstances ran (every chartIndex matches its chart position)',
        recA.instances.every(inst => charts.indexOf(inst.chart) === inst.chartIndex),
        'idx=' + recA.instances.map(i => i.chartIndex).join(',') +
        ' pos=' + recA.instances.map(i => charts.indexOf(i.chart)).join(','));
  check('reorderPane: chartIndex values are a permutation of 0..n-1',
        JSON.stringify(recA.instances.map(i => i.chartIndex).slice().sort((a, b) => a - b)) ===
        JSON.stringify(recA.instances.map((_, i) => i)),
        'sorted=' + recA.instances.map(i => i.chartIndex).slice().sort((a, b) => a - b).join(','));

  // ---- reorderPane: same date (no-op) ----
  const countBeforeSame = charts.length;
  const reorderSame = reorderPane('2026-11-02', '2026-11-02');
  check('reorderPane(same date) returns false', reorderSame === false, 'result=' + reorderSame);
  check('reorderPane(same date) does not change charts[]',
        charts.length === countBeforeSame, 'count=' + charts.length);

  // ---- reorderPane: unknown date ----
  const reorderUnknown = reorderPane('9999-99-99', '2026-11-03');
  check('reorderPane(unknown from) returns false', reorderUnknown === false, 'result=' + reorderUnknown);
}

// ---------------------------------------------------------------- menu.js
{
  // Fresh fake DOM for menu.js
  const boxes = new Map(); // date -> fake checkbox
  const makeBox = (date) => ({
    checked: false,
    dataset: { date: String(date) },
    listeners: {},
    addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); },
  });
  boxes.set('AVG', makeBox('AVG'));
  boxes.set('RATIO', makeBox('RATIO'));
  boxes.set('2026-11-01', makeBox('2026-11-01'));
  boxes.set('2026-11-02', makeBox('2026-11-02'));
  boxes.set('2026-11-03', makeBox('2026-11-03'));

  // pane-list container
  const paneListChildren = [];
  const paneList = {
    children: paneListChildren,
    appendChild: (el) => { paneListChildren.push(el); return el; },
  };

  // section-select element
  const sectionSelect = {
    value: '07-09am_open',
    children: [],
    appendChild: (opt) => { sectionSelect.children.push(opt); return opt; },
    listeners: {},
    addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); },
  };

  // statewrap element
  const statewrap = { hidden: false, listeners: {}, addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); } };
  const hideStateBtn = { listeners: {}, addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); } };
  const copyStateBtn = { listeners: {}, addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); } };

  const document = {
    getElementById: (id) => {
      if (id === 'section-select') return sectionSelect;
      if (id === 'pane-list') return paneList;
      if (id === 'hide-state') return hideStateBtn;
      if (id === 'copy-state') return copyStateBtn;
      if (id === 'statewrap') return statewrap;
      return null;
    },
    createElement: (tag) => {
      if (tag === 'option') {
        return { value: '', textContent: '', selected: false, appendChild: () => {} };
      }
      if (tag === 'label') {
        return {
          children: [],
          appendChild(child) { this.children.push(child); return child; },
        };
      }
      if (tag === 'input') {
        return {
          type: '',
          checked: false,
          dataset: {},
          listeners: {},
          addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); },
        };
      }
      return { textContent: '', appendChild: () => {}, listeners: {}, addEventListener: () => {} };
    },
    createTextNode: (text) => ({ textContent: text }),
  };
  globalThis.document = document;

  const payload = { section: '07-09am_open' };
  const SECTION_PAYLOADS = { '07-09am_open': '/path/to/payload.json' };
  const AVG_DATE = 'AVG';
  const RATIO_DATE = 'RATIO';

  // charts: AVG is visible, 2026-11-01 is visible, 2026-11-02 is NOT visible
  const charts = [
    { __date: 'AVG', __sectionEl: {}, __close: {} },
    { __date: '2026-11-01', __sectionEl: {}, __close: {} },
  ];

  // realSeries: the real (non-AVG) sessions
  const realSeries = [
    { date: '2026-11-01', bars: 91, spike_minutes: [10, 20] },
    { date: '2026-11-02', bars: 91, spike_minutes: [15] },
    { date: '2026-11-03', bars: 91, spike_minutes: [] },
  ];

  const ratioBlock = { minutes: [], max: [1, 2], min: [0.5, 0.8] };

  const stateObject = () => ({ section: payload.section, lines: [] });

  const logMessages = [];
  const log = (msg, level) => logMessages.push(msg + ' ' + (level || ''));

  // addPane / removePane spies (menu.js calls these from checkbox handlers)
  const addPaneCalls = [];
  const removePaneCalls = [];
  const addPane = (date) => { addPaneCalls.push(date); return true; };
  const removePane = (date) => { removePaneCalls.push(date); return true; };

  initMenu({
    SECTION_PAYLOADS, payload, AVG_DATE, RATIO_DATE, charts,
    addPane, removePane, realSeries, ratioBlock, stateObject, log,
  });

  // ---- section-select: options added for each SECTION_PAYLOADS key ----
  check('menu: section-select has one option per SECTION_PAYLOADS key',
        sectionSelect.children.length === Object.keys(SECTION_PAYLOADS).length,
        'options=' + sectionSelect.children.length);
  check('menu: current section option is selected',
        sectionSelect.children.some(o => o.value === payload.section && o.selected === true),
        'selected=' + sectionSelect.children.filter(o => o.selected).map(o => o.value).join(','));

  // ---- pane-list: AVG box first, then RATIO (if ratioBlock), then realSeries newest-first ----
  // With ratioBlock present: AVG, RATIO, 2026-11-03, 2026-11-02, 2026-11-01
  const labels = paneList.children;
  check('menu: pane-list has 5 labels (AVG + RATIO + 3 real days)',
        labels.length === 5, 'labels=' + labels.length);

  // Verify order: AVG first, RATIO second, then newest-first
  const firstBox = labels[0] && labels[0].children && labels[0].children[0];
  const secondBox = labels[1] && labels[1].children && labels[1].children[0];
  const thirdBox = labels[2] && labels[2].children && labels[2].children[0];
  const fourthBox = labels[3] && labels[3].children && labels[3].children[0];
  const fifthBox = labels[4] && labels[4].children && labels[4].children[0];

  check('menu: first label is AVG', firstBox && firstBox.dataset.date === 'AVG',
        'date=' + (firstBox && firstBox.dataset.date));
  check('menu: second label is RATIO', secondBox && secondBox.dataset.date === 'RATIO',
        'date=' + (secondBox && secondBox.dataset.date));
  check('menu: third label is newest real day (2026-11-03)',
        thirdBox && thirdBox.dataset.date === '2026-11-03',
        'date=' + (thirdBox && thirdBox.dataset.date));
  check('menu: fourth label is 2026-11-02',
        fourthBox && fourthBox.dataset.date === '2026-11-02',
        'date=' + (fourthBox && fourthBox.dataset.date));
  check('menu: fifth label is 2026-11-01',
        fifthBox && fifthBox.dataset.date === '2026-11-01',
        'date=' + (fifthBox && fifthBox.dataset.date));

  // ---- checkbox initial state reflects charts[] ----
  check('menu: AVG checkbox checked (AVG is in charts[])',
        firstBox && firstBox.checked === true, 'checked=' + (firstBox && firstBox.checked));
  check('menu: 2026-11-01 checkbox checked (in charts[])',
        fifthBox && fifthBox.checked === true, 'checked=' + (fifthBox && fifthBox.checked));
  check('menu: 2026-11-02 checkbox unchecked (not in charts[])',
        fourthBox && fourthBox.checked === false, 'checked=' + (fourthBox && fourthBox.checked));
  check('menu: 2026-11-03 checkbox unchecked (not in charts[])',
        thirdBox && thirdBox.checked === false, 'checked=' + (thirdBox && thirdBox.checked));

  // ---- checkbox change handler: clicking to check calls addPane ----
  const box02 = fourthBox; // 2026-11-02, currently unchecked
  box02.checked = true;
  const changeListener = box02.listeners['change'];
  check('menu: checkbox has a change listener', Array.isArray(changeListener) && changeListener.length === 1,
        'listeners=' + (changeListener && changeListener.length));
  changeListener[0]();
  check('menu: checking 2026-11-02 calls addPane("2026-11-02")',
        addPaneCalls.length === 1 && addPaneCalls[0] === '2026-11-02',
        'calls=' + JSON.stringify(addPaneCalls));

  // ---- checkbox change handler: unchecking calls removePane ----
  const box01 = fifthBox; // 2026-11-01, currently checked
  box01.checked = false;
  const changeListener2 = box01.listeners['change'];
  changeListener2[0]();
  check('menu: unchecking 2026-11-01 calls removePane("2026-11-01")',
        removePaneCalls.length === 1 && removePaneCalls[0] === '2026-11-01',
        'calls=' + JSON.stringify(removePaneCalls));

  // ---- hide-state button: toggles statewrap.hidden ----
  const hideListener = hideStateBtn.listeners['click'];
  check('menu: hide-state has a click listener', Array.isArray(hideListener) && hideListener.length === 1,
        'listeners=' + (hideListener && hideListener.length));
  hideListener[0]();
  check('menu: clicking hide-state toggles statewrap.hidden',
        statewrap.hidden === true, 'hidden=' + statewrap.hidden);
  hideListener[0]();
  check('menu: clicking hide-state again toggles back',
        statewrap.hidden === false, 'hidden=' + statewrap.hidden);

  // ---- copy-state button: calls navigator.clipboard.writeText and logs ----
  const clipWrites = [];
  const navigator = {
    clipboard: {
      writeText: (txt) => { clipWrites.push(txt); return Promise.resolve(); },
    },
  };
  // navigator is a getter-only accessor on globalThis in Node 26 - plain assignment throws.
  Object.defineProperty(globalThis, 'navigator', {
    value: navigator, configurable: true, writable: true,
  });

  const copyListener = copyStateBtn.listeners['click'];
  check('menu: copy-state has a click listener', Array.isArray(copyListener) && copyListener.length === 1,
        'listeners=' + (copyListener && copyListener.length));
  copyListener[0]();
  check('menu: copy-state calls navigator.clipboard.writeText',
        clipWrites.length === 1 && clipWrites[0].includes('"section"'),
        'writes=' + clipWrites.length + ' content=' + (clipWrites[0] ? clipWrites[0].slice(0, 40) : 'none'));
  check('menu: copy-state logs a message',
        logMessages.some(m => m.includes('state copied')),
        'log=' + logMessages.filter(m => m.includes('state copied')).join(' | '));
}

console.log('');
if (failures) { console.log('FAILED: ' + failures + ' check(s)'); process.exit(1); }
console.log('OK: panes (helpers + manage + menu) verified, ' + passCount + ' checks, 0 failures');
