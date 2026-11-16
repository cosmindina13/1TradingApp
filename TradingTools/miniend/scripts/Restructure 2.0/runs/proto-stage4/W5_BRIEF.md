# W5 brief — draggable lines with roles (READY, not dispatched)

Dispatch only after the user confirms `probe_range9_real.html` prints **ALIGNED**.

Model: any `*-free`. One subagent. Do NOT run alongside another — this is a single
file with a tight gate.

---

## Context the subagent must be given verbatim

PROJECT: E:/1TradingApp — a trading-analysis tool. Windows host; terminal is bash
(git-bash/MSYS). Use POSIX syntax and forward-slash paths for native tools.

PYTHON: E:/1TradingApp/.venv/Scripts/python.exe (NOT bare `python`).

### Absolute paths
```
TARGET (edit this one file):
  E:/1TradingApp/TradingTools/miniend/scripts/charttools/pages/spike_chart.html

PAYLOAD (read-only):
  E:/1TradingApp/TradingTools/miniend/scripts/1-230pm_open/chart/1230_chart_payload.json

VENDOR (do not modify):
  E:/1TradingApp/TradingTools/miniend/scripts/charttools/vendor/
    lightweight-charts.production.mjs   (5.3.0)
    vertical-line.js                    (1.0.1)
    fancy-canvas.mjs + 6 sub-modules    (2.1.0)

SCHEMA REFERENCE (read, do not edit yet):
  E:/1TradingApp/TradingTools/miniend/scripts/charttools/contract/payload_contract.py

STATE SCHEMA: miniend.state/1 — see the brief body below.
```

### MEASURED API FACTS — do not rediscover these
1. **`timeChanged()` returns a Delegate, not a timestamp.** Correct use:
   ```js
   line.timeChanged().subscribe(t => { /* t is the new time */ });
   ```
   `JSON.stringify(linePlugin.timeChanged())` throws
   `Converting circular structure to JSON`. Never serialize it — subscribe to it.
2. **`setTime(t)` fires that delegate.** That is the entire cross-pane sync channel:
   drag → `timeChanged()` → `setTime()` on every other pane's line instance.
3. **Chrome blocks ES-module imports of `file://` URLs.** The page MUST be opened
   over http from the running server:
   `http://127.0.0.1:8765/charttools/pages/spike_chart.html`
4. **Import specifiers must be root-relative absolute**, never `./vendor/...`:
   ```html
   <script type="importmap">
   {"imports": {
     "lightweight-charts": "/charttools/vendor/lightweight-charts.production.mjs",
     "fancy-canvas": "/charttools/vendor/fancy-canvas.mjs"
   }}
   </script>
   ```
5. **`--headless=new` does NOT fire requestAnimationFrame** (measured: 0-1 frames
   per 500ms vs 122 in a headed window). LWC applies range/line changes inside a rAF
   chain, so headless silently drops them. **Verify drag behaviour in a HEADED
   window.** Headless is acceptable only for import/DOM/console checks.
6. The page already has 17 panes, a shared-x sync (`applyRange` + `sameRange`
   guard), `spike_minutes` markers, and a `#log` div plus `window.onerror` handler.
   **Extend it. Do not rewrite it.**

### What "done" means (the gate)
```
1. N vertical lines, each draggable, each carrying {id, t, role, label}
2. roles are a closed set: delimiter | marker | reference
3. dragging a line in ANY pane moves it to the SAME clock minute in all 17 panes
4. snap is 1 minute (the store's grain) -- sub-minute implies precision that is not there
5. a live "state" panel shows the lines[] array as miniend.state/1 JSON
6. zero console errors in a HEADED window
```

### miniend.state/1 (the contract between page and agent)
```json
{
  "schema": "miniend.state/1",
  "generated_at_utc": "2026-11-16T00:00:00Z",
  "section": "1-230pm_open",
  "days": ["2026-07-30", "..."],
  "lines": [
    {"id": "L1", "t": "13:20", "role": "delimiter", "label": "leg start",
     "bar": {"ts": "2026-07-30T13:20:00Z", "close": 29432.25, "volume": 1840}},
    {"id": "L2", "t": "13:40", "role": "delimiter", "label": "leg end"},
    {"id": "L3", "t": "13:30", "role": "marker",    "label": "peak"}
  ],
  "measure": {"between": ["L1", "L2"], "peak": "L3", "unit": "ticks"}
}
```
**`role` is load-bearing.** Without it three lines are three decorations. With it the
machine knows "L1 and L2 delimit, L3 is the extremum inside them".

**D16 (locked): every line carries its resolved `bar`** — `{ts, close, volume}`.
It makes the state file self-contained so the agent need not re-query. `days[]` is in
the same file, so re-querying stays possible.

**D18 (locked): NO snap-to-extremum in v1.** The marker snaps to the minute like every
other line. A tool that silently moves a line the user placed is lying about where
they put it.

### Scope fence
Create/edit ONLY `charttools/pages/spike_chart.html`.
Do NOT modify: the payload JSON, `charttools/vendor/**`, `charttools/contract/**`,
`charttools/serve.py`, any section's files. Do NOT git commit.
Do NOT add save/POST yet — that is W6.

### How to verify (must actually run, not eyeball)
Canvas behaviour needs requestAnimationFrame, and **rAF only runs in a VISIBLE
window**. Measured: the Hermes preview pane reports `visibilityState: hidden` and
0 rAF frames; `--headless=new` gives 0-1. Only a real window reaches ~120.

Two tools exist for this. Use them.

**1. Start a visible Chrome with a debug port (once per session):**
```bash
"C:/Program Files/Google/Chrome/Application/chrome.exe" \
  --remote-debugging-port=9333 \
  --user-data-dir="C:/Users/cosmin/AppData/Local/Temp/cdp_w5" \
  --no-first-run --window-size=1500,1100 \
  "http://127.0.0.1:8765/charttools/pages/spike_chart.html"
```

**2. Read the page back (stdlib only, no dependencies):**
```bash
python charttools/tools/cdp_eval.py "document.getElementById('log').innerText"
```

**3. Expose your state for testing.** The page currently keeps `charts` inside a
module scope, so nothing outside can inspect it. Add, right after the sync is armed:
```js
window.__chartState = () => ({
  charts: charts.length,
  lines: lines.map(l => ({ id: l.id, t: l.t, role: l.role, label: l.label })),
  ranges: charts.map(c => {
    const r = c.timeScale().getVisibleLogicalRange();
    return r ? r.from.toFixed(2) + '..' + r.to.toFixed(2) : null;
  }),
});
```
That makes the gate a reading instead of a screenshot.

**4. Add a `?selftest=1` block** that:
   - sets two delimiter lines and one marker,
   - programmatically calls the same handler a drag would,
   - waits ~800ms,
   - asserts every pane's line reports the SAME clock time,
   - prints `LINES_OK <n>` or `LINES_DRIFT <detail>` to the console and `#log`.

**Then the gate is:**
```bash
python charttools/tools/cdp_eval.py "window.__chartState()"
# expect: 17 charts, the lines with roles from the closed set,
#         and all ranges equal (shared x)
```

If rAF reports 0 frames in your run, the test is INVALID — say so rather than
reporting a pass. Do not verify motion headless.

FINISH WITH:
```
VERIFIED:
  <exact commands run>
  <real output, verbatim>
  raf_frames: <number>   (must be > 0)
  lines_created: <n>
  roles_seen: <list>
  console_errors: <none | list>
  files_written: <path>
```
If a gate fails, say so plainly with the real error rather than claiming success.