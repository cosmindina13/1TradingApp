"""
Utility JS functions for HTML report.
Contains: fmt(), fmt_pct(), esc(), cell_class(), toggleDetail(), showTab(), sortTable(), filterSessions()
"""

RENDERER_JS = """
// ── Utilities ──────────────────────────────────────────────────

function fmt(v, prefix, dec) {
  if (v === null || v === undefined || v === '—') return '—';
  prefix = prefix || '$';
  dec = dec !== undefined ? dec : 2;
  if (typeof v === 'string') return v;
  if (prefix === '$') {
    if (v >= 0) return '+$' + Number(v).toLocaleString('en', {minimumFractionDigits:dec,maximumFractionDigits:dec});
    return '-$' + Math.abs(v).toLocaleString('en', {minimumFractionDigits:dec,maximumFractionDigits:dec});
  }
  return v;
}

function fmt_pct(v) {
  if (v === null || v === undefined) return '—';
  return v + '%';
}

function esc(s) {
  if (!s) return '—';
  return String(s).replace(/&/g,'&').replace(/</g,'<').replace(/>/g,'>').replace(/"/g,'"');
}

function cell_class(val, inverse, pct, money) {
  if (val === null || val === undefined) return 'cell-neutral';
  if (pct) {
    if (val >= 60) return 'cell-good';
    if (val >= 40) return 'cell-warn';
    return 'cell-bad';
  }
  if (money) {
    if (val > 0) return 'cell-good';
    if (val < 0) return 'cell-bad';
    return 'cell-neutral';
  }
  return 'cell-neutral';
}

// ── Interactivity ──────────────────────────────────────────────

function toggleDetail(idx) {
  const el = document.getElementById('detail-' + idx);
  const toggle = event.target;
  if (el.classList.contains('open')) {
    el.classList.remove('open');
    toggle.textContent = '▸ Details';
  } else {
    el.classList.add('open');
    toggle.textContent = '▾ Hide';
  }
}

function showTab(tab) {
  document.querySelectorAll('.tab-content').forEach(t => t.style.display = 'none');
  document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
  document.getElementById('tab-' + tab).style.display = 'block';
  event.target.classList.add('active');
}

let sortState = {};

function sortTable(col, tableId) {
  const table = document.getElementById(tableId);
  const tbody = table.querySelector('tbody');
  const rows = Array.from(tbody.querySelectorAll('tr.session-row'));
  const key = tableId + '-' + col;
  sortState[key] = sortState[key] === 'asc' ? 'desc' : 'asc';
  const dir = sortState[key] === 'asc' ? 1 : -1;

  // Update sort arrows
  table.querySelectorAll('th').forEach((th, i) => {
    th.classList.remove('sorted');
    const arrow = th.querySelector('.sort-arrow');
    if (arrow) arrow.textContent = '↕';
  });
  const th = table.querySelectorAll('th')[col];
  th.classList.add('sorted');
  th.querySelector('.sort-arrow').textContent = sortState[key] === 'asc' ? '↑' : '↓';

  rows.sort((a, b) => {
    const va = a.cells[col]?.textContent.trim() || '0';
    const vb = b.cells[col]?.textContent.trim() || '0';
    const na = parseFloat(va.replace(/[^0-9.-]/g, ''));
    const nb = parseFloat(vb.replace(/[^0-9.-]/g, ''));
    if (!isNaN(na) && !isNaN(nb)) return (na - nb) * dir;
    return va.localeCompare(vb) * dir;
  });

  rows.forEach(r => tbody.appendChild(r));
}

function filterSessions() {
  const filter = document.getElementById('sessionFilter').value.toLowerCase();
  const instrument = document.getElementById('instrumentFilter').value;
  document.querySelectorAll('.session-row').forEach(row => {
    const name = row.cells[0].textContent.toLowerCase();
    const mkt = row.cells[2].textContent.trim();
    const match = name.includes(filter) && (!instrument || mkt === instrument);
    row.style.display = match ? '' : 'none';
  });
}

// ── Init ───────────────────────────────────────────────────────
render();
"""
