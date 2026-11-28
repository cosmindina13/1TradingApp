// Pane lifecycle: add, remove, reorder.
//
// charts[] is the single ordered list of VISIBLE charts, and the DOM order of #panes must
// always equal it. Every chart carries __date / __sectionEl / __section, so a pane is
// identified by its date, never by an array index that a sibling splice could invalidate.
//
// AVG is special: it is pinned at index 0. addPane inserts the new section directly after
// AVG rather than at the end, because reordering AVG afterwards kept losing to the append.
export function initPaneManage(CTX) {
  const {
    charts, paneByDate, log, buildPane, AVG_DATE, drawLegEvents, panesEl, wirePane,
    lines, TOOLBAR, timeOfMinute, SYNC, fitAll, FULL, PANE_HELPERS, scheduleState,
  } = CTX;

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
    const inst = TOOLBAR.attachInstance(charts.length - 1, rec, timeOfMinute(rec.minute));
    if (inst) rec.instances.push(inst);
  }
  SYNC.subscribeRange(chart);
  fitAll();
  SYNC.applyRange(SYNC.getLastPushed() || FULL);
  PANE_HELPERS.setPaneChecked(date, true);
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
  PANE_HELPERS.reindexInstances();
  fitAll();
  SYNC.applyRange(SYNC.getLastPushed() || FULL);
  PANE_HELPERS.setPaneChecked(date, false);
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
  PANE_HELPERS.reindexInstances();
  fitAll();
  SYNC.applyRange(SYNC.getLastPushed() || FULL);
  scheduleState();
  log('panes reordered: ' + charts.map(c => c.__date).join(' > '), 'ok');
  return true;
}

  return { addPane, removePane, reorderPane };
}
