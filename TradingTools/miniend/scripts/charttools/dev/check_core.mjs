// Verifies the REAL makeLineIds() from chart/core/ids.js and initSyncX() from
// chart/core/sync-x.js -- the same modules the page runs -- against the
// behaviours described in their source.
//
// sync-x's requestAnimationFrame chain is what makes this testable without a
// browser: the module defers applyRange(FULL) to a double rAF, and here the rAF
// fake calls the callback immediately (synchronously), so the double-rAF arms
// and fires before initSyncX returns.
//
// Run:  node dev/check_core.mjs
import { makeLineIds } from '../chart/core/ids.js';
import { initSyncX } from '../chart/core/sync-x.js';

let failures = 0;
const check = (label, cond, extra = '') => {
  console.log((cond ? 'PASS  ' : 'FAIL  ') + label + (extra ? '  ' + extra : ''));
  if (!cond) failures++;
};

// ---------------------------------------------------------------- ids.js
{
  const ids = makeLineIds();
  const l1 = ids.next();
  const l2 = ids.next();
  const l3 = ids.next();
  check('next() three times returns L1, L2, L3',
        l1 === 'L1' && l2 === 'L2' && l3 === 'L3',
        [l1, l2, l3].join(','));
  check('count() === 3 after three next()', ids.count() === 3, 'count=' + ids.count());

  ids.reset();
  const l4 = ids.next();
  check('reset() then next() returns L1', l4 === 'L1', 'got ' + l4);
  check('count() === 1 after reset + next()', ids.count() === 1, 'count=' + ids.count());

  const a = makeLineIds();
  const b = makeLineIds();
  a.next(); a.next(); b.next();
  check('instances are independent: a.next() twice then a is L2', a.count() === 2,
        'a.count=' + a.count());
  check('instances are independent: b.next() once then b is L1', b.count() === 1,
        'b.count=' + b.count());
  const a3 = a.next();
  const b2 = b.next();
  check('independence: a continues at L3, b at L2', a3 === 'L3' && b2 === 'L2',
        a3 + ',' + b2);
}

// ---------------------------------------------------------------- sync-x.js
// The rAF fake must be installed before initSyncX() is called.
globalThis.document = { getElementById: () => ({ addEventListener: () => {} }) };
globalThis.requestAnimationFrame = (fn) => { fn(); return 1; };

function fakeChart() {
  const subs = [];
  let range = null;
  let applies = 0;
  return {
    timeScale: () => ({
      subscribeVisibleLogicalRangeChange: (fn) => subs.push(fn),
      setVisibleLogicalRange: (r) => { range = r; applies++; },
    }),
    emit: (r) => subs.forEach((fn) => fn(r)),
    getRange: () => range,
    applies: () => applies,
  };
}

const charts = [fakeChart(), fakeChart()];
const logMessages = [];
const log = (msg) => logMessages.push(msg);
const FULL = { from: 0, to: 200 };

const { getLastPushed } = initSyncX({ charts, log, FULL });

// a) the double rAF armed the initial FULL push before initSyncX returned
check('getLastPushed() equals FULL after init (double rAF armed it)',
      getLastPushed() !== null && getLastPushed().from === FULL.from && getLastPushed().to === FULL.to,
      JSON.stringify(getLastPushed()));

// b) emitting a new range on chart[0] propagates to chart[1]
charts[0].emit({ from: 5, to: 9 });
check('emitting {5,9} on chart[0] propagates to chart[1]',
      charts[1].getRange() !== null && charts[1].getRange().from === 5 && charts[1].getRange().to === 9,
      JSON.stringify(charts[1].getRange()));

// c) emitting the same range again is treated as our own echo (no new apply)
const appliesBefore = charts[1].applies();
charts[0].emit({ from: 5, to: 9 });
check('re-emitting the same range is an echo (no extra apply on chart[1])',
      charts[1].applies() === appliesBefore,
      'applies=' + charts[1].applies() + ' (was ' + appliesBefore + ')');

// d) a removed pane does not propagate
const removed = charts[1];
charts.splice(1, 1);
charts[0].emit({ from: 7, to: 11 });
check('removed pane does not propagate (removed pane range unchanged)',
      removed.getRange() !== null && removed.getRange().from === 5 && removed.getRange().to === 9,
      'removed range=' + JSON.stringify(removed.getRange()));

// e) emit(null) is ignored and throws nothing
let threw = null;
try {
  charts[0].emit(null);
} catch (e) {
  threw = e;
}
check('emit(null) is ignored and throws nothing', threw === null, threw ? String(threw) : 'no throw');

// f) after a real propagation, getLastPushed() matches the last applied range
charts[0].emit({ from: 15, to: 40 });
check('getLastPushed() matches last applied range after real propagation',
      getLastPushed() !== null && getLastPushed().from === 15 && getLastPushed().to === 40,
      JSON.stringify(getLastPushed()));

console.log('');
if (failures) { console.log('FAILED: ' + failures + ' check(s)'); process.exit(1); }
console.log('OK: core (ids + sync-x) verified, 13 checks, 0 failures');
