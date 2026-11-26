// Verifies the REAL bandTipRows() source extracted from spike_chart.html against the
// REAL band_lookup.json — no re-implementation, no DOM.
import fs from 'node:fs';

const html = fs.readFileSync('charttools/pages/spike_chart.html', 'utf8');
const m = html.match(/function bandTipRows\(date, minute\) \{[\s\S]*?\r?\n\}\r?\n/);
if (!m) { console.log('FAIL: bandTipRows not found in spike_chart.html'); process.exit(1); }
const lookup = JSON.parse(fs.readFileSync('charttools/state/band_lookup.json', 'utf8'));

const harness = `
const AVG_DATE = 'AVG';
const BAND_BIN_START = 6 * 60 + 45;
const BAND_BIN_END = 9 * 60 + 9;
const MIN = m => String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
const BAND_LOOKUP = new Map(Object.entries(LOOKUP));
let bandLookupState = 'ok';
${m[0]}
globalThis.__bandTipRows = bandTipRows;
globalThis.__setState = s => { bandLookupState = s; };
`;
new Function('LOOKUP', harness)(lookup);
const f = globalThis.__bandTipRows;

const cases = [
  ['AVG', 447, 'in 07:24-07:30 band (07:27 bin)'],
  ['AVG', 537, 'in 08:56-08:59 band (08:57 bin)'],
  ['AVG', 405, 'first bin 06:45 (median/up null)'],
  ['AVG', 549, 'last bin 09:09'],
  ['AVG', 420, 'off-band bin 07:00'],
  ['2026-09-15', 447, 'real day pane — now shows the four lookup rows (pane-wide rollout)'],
];
for (const [d, minute, why] of cases) {
  console.log(`${d} ${String(minute).padStart(3)}  ${JSON.stringify(f(d, minute))}   // ${why}`);
}
globalThis.__setState('missing');
console.log('missing state ->', JSON.stringify(f('AVG', 447)));
