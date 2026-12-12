// Header menu chrome: the section switcher, the newest-first day checkboxes,
// and the state panel's hide/copy buttons.
//
// The AVG pseudo-day is the FIRST entry and starts unchecked: it is a comparison layer
// over the days below it, so it reads as a header, not as a session.
// Newest first is required (string sort descending is exact for YYYY-MM-DD).
export function initMenu(CTX) {
  const { SECTION_PAYLOADS, payload, AVG_DATE, RATIO_DATE, charts, addPane, removePane,
          realSeries, ratioBlock, stateObject, log } = CTX;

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
document.getElementById('copy-state').addEventListener('click', async (ev) => {
  const btn = ev.currentTarget;
  const msg = document.getElementById('copy-msg');
  const txt = JSON.stringify(stateObject(), null, 2);
  let ok = false;
  try { await navigator.clipboard.writeText(txt); ok = true; } catch (e) { ok = false; }
  delete btn.dataset.copied; delete btn.dataset.failed;
  if (ok) btn.dataset.copied = ''; else btn.dataset.failed = '';
  if (msg) msg.textContent = ok ? 'Copied ' + txt.length + ' chars' : 'Copy failed';
  log(ok ? 'state copied to clipboard (' + txt.length + ' chars)'
        : 'copy failed - clipboard denied or unavailable', ok ? 'ok' : 'bad');
});
}
