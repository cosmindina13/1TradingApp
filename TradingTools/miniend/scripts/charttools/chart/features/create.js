// Creating a line: normalise the minute, build one record, attach an instance to every
// pane, then refresh the picker and the state readout.
//
// Snapping is deliberate - `clampIdx` pins a numeric minute into the payload's window and
// `minuteOfHHMM` snaps a string one, so a line can never sit outside the data.
export function initCreateLine(CTX) {
  const {
    X0, clampIdx, minuteOfHHMM, LINE_IDS, hhmmOfMinute, ROLES, timeOfMinute,
    charts, lines, lineById, scheduleState, log, TOOLBAR,
  } = CTX;

function createLine({ t, role, label }) {
  const minute = typeof t === 'number' ? X0 + clampIdx(t - X0) : minuteOfHHMM(t);
  const rec = {
    id: LINE_IDS.next(),
    t: hhmmOfMinute(minute),
    minute,
    role: ROLES.includes(role) ? role : 'delimiter',
    label: label || '',
    instances: [],
  };
  const time = timeOfMinute(rec.minute);
  for (let ci = 0; ci < charts.length; ci++) {
    const inst = TOOLBAR.attachInstance(ci, rec, time);
    if (inst) rec.instances.push(inst);
  }
  lines.push(rec);
  lineById.set(rec.id, rec);
  TOOLBAR.rebuildLineSelect();
  scheduleState();
  log('line ' + rec.id + ' ' + rec.role + ' @ ' + rec.t + ' on ' + rec.instances.length + '/' + charts.length + ' panes' +
      (rec.label ? ' · ' + rec.label : ''), 'ok');
  return rec;
}

  return { createLine };
}
