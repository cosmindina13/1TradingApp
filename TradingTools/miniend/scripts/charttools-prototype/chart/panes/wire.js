// Per-pane interactions: the x button, drag-to-reorder, and double-click to place a line.
//
// This module is initialised BEFORE the boot loop that builds the panes, so it cannot hold
// direct references to PANES / CREATE / minuteOf / roleSel - those are declared later in the
// page. It receives getters instead, and every one of them is only called from an event
// handler, i.e. long after the page has finished loading.
//
// The x is a BUTTON inside the drag handle, so it stops propagation: without that a click
// would also start a drag. dragover must preventDefault or the drop never fires at all.
export function initWirePane(CTX) {
  const { log, getPanes, getCreate, getMinuteOf, getRoleSel } = CTX;

function wirePane(chart) {
  const head = chart.__head;
  const sectionEl = chart.__sectionEl;
  if (!head || !sectionEl) return;

  const xBtn = head.querySelector('.pane-x');
  if (xBtn) xBtn.addEventListener('click', ev => {
    ev.preventDefault();
    ev.stopPropagation();          // the head is also a drag handle: the × is a button, not a drag
    getPanes().removePane(chart.__date);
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
    getPanes().reorderPane(from, chart.__date);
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
      getCreate().createLine({ t: getMinuteOf()(sec), role: getRoleSel().value, label: '' });
    } catch (e) {
      log('dblclick: ' + ((e && e.message) || e), 'warn');
    }
  });
}

  return { wirePane };
}
