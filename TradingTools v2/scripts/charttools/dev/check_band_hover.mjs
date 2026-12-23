// Verifies the REAL bandTipRows() -- imported from chart/features/bandtip.js, the same
// module the page runs -- against the REAL payload's band_lookup.
//
// This file used to regex-scrape the function out of spike_chart.html and rebuild its
// dependencies by hand, then PRINT the rows. It never asserted anything, which is how it
// twice passed against a stub. Now it imports the module and checks behaviour.
//
// Run:  node dev/check_band_hover.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { initBandTip } from '../chart/features/bandtip.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PAYLOAD = path.resolve(HERE, '..', '..', '07-09am_open', 'chart', '0700_chart_payload.json');
const payload = JSON.parse(fs.readFileSync(PAYLOAD, 'utf8'));

if (!payload.band_grid) throw new Error('payload has no band_grid');
if (!payload.band_lookup || !Object.keys(payload.band_lookup).length) {
  throw new Error('payload has no band_lookup');
}

const MIN = m =>
  String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');

let state = 'ok';
const grid = payload.band_grid;
const BAND_LOOKUP = new Map(Object.entries(payload.band_lookup));

const { bandTipRows } = initBandTip({
  BAND_LOOKUP,
  MIN,
  getState: () => state,
  getGrid: () => grid,
});

let failures = 0;
const check = (label, cond, extra = '') => {
  console.log((cond ? 'PASS  ' : 'FAIL  ') + label + (extra ? '  ' + extra : ''));
  if (!cond) failures++;
};

const bins = grid.bins;
const missing = bins.filter(b => !BAND_LOOKUP.has(MIN(b)));
check('every grid bin has a lookup record', missing.length === 0,
      missing.length ? 'missing: ' + missing.map(MIN).join(',') : bins.length + ' bins');

const mid = bins[Math.floor(bins.length / 2)];
const rows = bandTipRows('AVG', mid + 1);
check('mid-bin returns 4 rows', rows.length === 4, JSON.stringify(rows));
check('row 0 names the shapes', String(rows[0]).startsWith('shapes '), rows[0]);
check('row 1 is a median', String(rows[1]).startsWith('median '), rows[1]);
check('row 2 is a length', String(rows[2]).startsWith('length '), rows[2]);
check('row 3 is an up-pct', String(rows[3]).startsWith('up '), rows[3]);

check('minute before grid returns []', bandTipRows('AVG', grid.start_min - 1).length === 0);
check('minute after grid returns []', bandTipRows('AVG', grid.end_min + 1).length === 0);

state = 'missing';
check('missing state reports MISSING', String(bandTipRows('AVG', mid)[0]).includes('MISSING'));
state = 'pending';
check('pending state reports pending', String(bandTipRows('AVG', mid)[0]).includes('pending'));
state = 'ok';

const edge = bins[3];
check('bin edge and edge+1 share a bin',
      JSON.stringify(bandTipRows('AVG', edge)) === JSON.stringify(bandTipRows('AVG', edge + 1)));

check('day pane matches AVG', JSON.stringify(bandTipRows('2026-09-15', mid + 1)) === JSON.stringify(rows));

console.log('');
console.log('sample @', MIN(mid), '->', JSON.stringify(rows));
if (failures) { console.log('FAILED: ' + failures + ' check(s)'); process.exit(1); }
console.log('OK: bandTipRows verified against ' + Object.keys(payload.band_lookup).length + ' real bins');
