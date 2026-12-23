// Shared-x propagation: one visible logical range across every visible pane.
//
// MEASURED (2026-11-16): LWC applies a visible-logical-range change inside a
// requestAnimationFrame chain. In a real visible window that runs and this sync works.
// Under --headless=new rAF never fires (0-1 frames), so every deferred range change is
// silently dropped and the sync LOOKS broken. It is not. Verify motion in a headed window.
//
// The loop guard is deliberately minimal: ignore an echo whose endpoints already match
// what we last pushed. No time-based suppression -- that silently swallows a real second
// drag, and a tool that ignores input is worse than one that echoes.
export function initSyncX(CTX) {
  const { charts, log, FULL } = CTX;

// Shared-x propagation.
//
// MEASURED (2026-11-16): LWC applies a visible-logical-range change inside a
// requestAnimationFrame chain. In a real visible window that runs (122 frames per
// 500ms) and this sync works -- probe_range9_real prints SYNC ALIGNED 4/4. Under
// `--headless=new` rAF never fires (0-1 frames), so every deferred range change is
// silently dropped and the sync LOOKS broken. It is not. Verify motion in a headed
// window; headless is for imports/DOM/console only.
//
// The loop guard is deliberately minimal: ignore an echo whose endpoints already
// match what we last pushed. No time-based suppression -- a suppression window
// silently swallows a real second drag that lands inside it, and a tool that
// ignores input is worse than one that echoes.
let lastPushed = null;
const sameRange = (a, b) =>
  !!a && !!b && Math.abs(a.from - b.from) < 1e-6 && Math.abs(a.to - b.to) < 1e-6;

function applyRange(range) {
  lastPushed = { from: range.from, to: range.to };
  for (const c of charts) c.timeScale().setVisibleLogicalRange(range);
}

// One subscription per VISIBLE chart; attached at build time and for every pane
// added later (addPane). A removed chart may still fire one last deferred event,
// so the body is guarded twice: the chart must still be in `charts[]`, and any
// throw is a WARN, never a dead page.
function subscribeRange(chart) {
  chart.timeScale().subscribeVisibleLogicalRangeChange(range => {
    if (!range) return;
    try {
      if (!charts.includes(chart)) return;        // pane was removed
      if (sameRange(range, lastPushed)) return;   // our own echo, already applied
      applyRange(range);                          // a real user change -> follow it
    } catch (e) {
      log('sync: ' + ((e && e.message) || e), 'warn');
    }
  });
}

for (const c of charts) subscribeRange(c);

// Arm only after first layout, so an early pane's late FULL resolution cannot
// land on top of the user's first drag.
requestAnimationFrame(() => requestAnimationFrame(() => applyRange(FULL)));

document.getElementById('reset-x').addEventListener('click', () => applyRange(FULL));

  return { subscribeRange, applyRange, getLastPushed: () => lastPushed };
}
