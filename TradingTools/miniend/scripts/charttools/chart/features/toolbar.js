// Toolbar line picker + the state readout.
//
// rebuildLineSelect keeps LAST LINE ON TOP. renderState is async-coalesced by
// scheduleState (one rAF per burst); `applying` is its reentrancy guard, so it lives
// here rather than in the page - it is never read from outside this module.
export function initToolbar(CTX) {
  const {
    ROLES, ROLE_STYLE, clampIdx, hhmmOfMinute, lineById, lines, minuteOf,
    minuteOfHHMM, scheduleState, SPIKE, VerticalLine, charts, noteEl,
    stateCountEl, stateEl, stateObject, timeOfMinute,
  } = CTX;

  let applying = 0;                       // >0 while we are pushing a line update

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

  return { rebuildLineSelect, renderState, applyMinute, attachInstance };
}
