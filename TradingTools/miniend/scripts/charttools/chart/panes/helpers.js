// Small helpers shared by every pane mutation (add / remove / reorder).
//
// paneCheckbox is the only place that knows how a day maps to its checkbox, so both
// paths tick the box through it instead of duplicating the selector.
//
// reindexInstances re-syncs every instance's chartIndex with charts[] after an insert or
// a splice - a stale index points a line at the wrong pane, which looks like data drift.
export function initPaneHelpers(CTX) {
  const { lines, charts } = CTX;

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

  return { setPaneChecked, reindexInstances };
}
