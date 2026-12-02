// The save layer: POST to the local server, fall back to a Blob download.
// Extracted from the page's bootstrap (B3 slice 1) so saving is one importable unit.
//
// The server is OPTIONAL: double-clicking the page still saves via Blob + <a download>.
// Idempotent by construction: the same lines produce byte-identical JSON.
export function initSave(CTX) {
  const { payload, stateObject, log, scheduleState } = CTX;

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
    // AbortSignal.timeout: the controller existed only to abort a hung request.
    let res;
    try {
      res = await fetch('http://127.0.0.1:8765/api/state', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: text,
        signal: AbortSignal.timeout(2500),   // don't hang if nothing listens
      });
    } finally {
      // no timer to clear: AbortSignal.timeout self-cleans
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

  return { save, fileName };
}
