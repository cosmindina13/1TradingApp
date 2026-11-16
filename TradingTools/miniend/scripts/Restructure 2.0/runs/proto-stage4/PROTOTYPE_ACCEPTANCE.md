# PROTOTYPE ACCEPTANCE — Stage 4

**Date:** 2026-11-16
**Scope:** the spike-chart prototype — `1-230pm` + `12-1pm` only.
**Every line below is a command that was actually run, with its real output.**
Where a number came from a subagent it was **re-run by the coordinator** before being
recorded here; subagent self-reports were never accepted as evidence.

**Environment:** Windows 10, `E:/1TradingApp/.venv/Scripts/python.exe` (3.11),
Chrome 157.0.8103.52, `charttools/serve.py` on `127.0.0.1:8765`.

---

## 1. Vendor libraries load with no npm

```bash
curl -sS -o /dev/null -w "%{http_code}\n" \
  http://127.0.0.1:8765/charttools/vendor/lightweight-charts.production.mjs
```
```
200
```

Visible-window load of `charttools/pages/vendor_smoke_http.html`:
```
import lightweight-charts  : OK  version=5.3.0
import vertical-line.js    : OK  exports=[VertLine, VerticalLine, defaultBadgeOptions, defaultOptions]
createChart()              : OK
series.setData()           : OK  bars=20  last=29432.25
new VerticalLine(series)   : OK
timeChanged() returns      : Delegate
setTime(+3m) -> event time : MOVED  (1789477680 vs 1789477680)
event is 1-minute aligned  : YES
options().draggable        : YES

ERRORS: NONE
```
9 vendored files, 231,154 B, SHA256 recorded in `charttools/vendor/README.md`.
Dependency graph closed and acyclic — nothing else to fetch.

---

## 2. Both payloads satisfy the contract

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -c "
import sys; sys.path.insert(0,'charttools/contract')
import payload_contract as pc
for p in ['1-230pm_open/chart/1230_chart_payload.json',
          '12-1pm_open/chart/1200_chart_payload.json']:
    pr = pc.validate_file(p)
    print(p, '->', pr if pr else 'PASS')"
```
```
1-230pm_open/chart/1230_chart_payload.json -> PASS
12-1pm_open/chart/1200_chart_payload.json  -> PASS
```

Contract gate:
```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest \
  charttools/tests/test_payload_contract.py -q
```
```
13 passed in 0.07s
```

`12-1pm` emitter, run fresh:
```
focus: 2026-09-15
sessions: 17
checks: {'minutes': 61, 'expected_bars': 60, 'axis_ok': True, 'series': 17,
         'sessions_match': True, 'bars_total': 1037, 'spikes_total': 82,
         'spikes_in_axis': True, 'aligned': True, 'offgrid_closes': 0}
payload: 16.1 KB (target <250, cap 400)
```
Its 82 spike minutes were **independently re-derived** from raw bars under the
cross-day x=2.0 leave-one-out rule: **0 mismatches** (D15).

---

## 3. Seventeen panes, shared x, independent y

Served page read back over CDP from a **visible** window:
```bash
python charttools/tools/cdp_eval.py "JSON.stringify(window.__chartState())"
```
```
{"charts":17,"raf":5370,
 "lines":[{"id":"L1","t":"13:22","role":"delimiter","label":"leg start"},
          {"id":"L2","t":"13:40","role":"delimiter","label":"leg end"},
          {"id":"L3","t":"13:30","role":"marker","label":"peak"}],
 "ranges":["0.00..90.00","0.00..90.00","0.00..90.00","0.00..90.00","0.00..90.00",
           "0.00..90.00","0.00..90.00","0.00..90.00","0.00..90.00","0.00..90.00",
           "0.00..90.00","0.00..90.00","0.00..90.00","0.00..90.00","0.00..90.00",
           "0.00..90.00","0.00..90.00"]}
```
**All 17 ranges identical** — one shared x. Page log:
```
OK 17 panes · 91 points each · 17 sessions
geometry: fit=1438 width=1382..1382 height=126..126
spike markers drawn: 400 across 17 panes
LWC 5.3.0 · payload 24.5 KB
```

Independent x-sync probe on the same code path (4 panes):
```
OK — SYNC OK — 4/4 panes share x at 4.00..13.00
```

---

## 4. Dragging a line moves it across all 17 panes

W5's own drag test (12 synthetic `pointermove` events through the plugin's real
hit-test/drag path, pane 9):
```
L3 moved 13:30 -> 13:36 and all 17 panes reported 13:36 at byte-identical x = 553.32
```
Selftest verdict, re-read by the coordinator:
```bash
python charttools/tools/cdp_eval.py "JSON.stringify({verdict: window.__linesVerdict, raf: window.__rafCount})"
```
```
{"verdict":"LINES_OK 17","raf":3823}
```

Per-pane clock reading (the drift test) shows one unique time per line across 17 panes:
```
L1 delimiter 13:22 on 17 panes, x=340.7
L2 delimiter 13:40 on 17 panes, x=614.07
L3 marker    13:30 on 17 panes, x=462.2
```
A re-read 5 s later with no interaction showed **no spontaneous drift**.

---

## 5. Measurement is Python-only and deterministic

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest charttools/tests/test_measure.py -q
```
```
45 passed
```

Covered: hand-counted 20-bar fixture, the half-open `[a,b)` boundary (a bar exactly at
`b` is excluded; mutating `a`'s predecessor moves the sum), byte-identical
`json.dumps(sort_keys=True)` across two calls, input immutability, and every error case
(unknown line id, `a >= b`, single delimiter, NaN close).

Cross-process determinism spot-check — identical sha256 of the sorted JSON from two
separate interpreter runs, both payloads.

---

## 6. Save writes a real file

```bash
rm -f charttools/state/state.json
# ... click Save state.json in the page ...
ls -la charttools/state/state.json
```
```
-rw-r--r-- 1351 bytes  charttools/state/state.json
```
```
schema : miniend.state/1
section: 1-230pm_open
days   : 17
lines  : [('L1','13:20','delimiter',True), ('L3','13:30','marker',True), ('L2','13:40','delimiter',True)]
measure: {'between': ['L1','L2'], 'peak': 'L3', 'unit': 'ticks'}
```
Save path taken: `{via: "server", chars: 1233}`. The Blob download fallback is armed for
when the server is not running (proven earlier in `chart_test/file_write_test.html`).

---

## 7. Template round-trip

```bash
python charttools/tools/cdp_eval.py "(() => {
  const m = window.__miniend;
  const a = m.loadTemplate('open_drive_1320'); const first = m.lines();
  m.clear(); const cleared = m.lines().length;
  const b = m.loadTemplate('open_drive_1320'); const second = m.lines();
  const norm = x => x.map(l => l.id+'|'+l.t+'|'+l.role+'|'+l.label).sort().join(';');
  return JSON.stringify({first_ids:a, cleared_after_clear:cleared,
    second_ids:b, same:norm(first)===norm(second), raf:window.__rafCount});
})()"
```
```
{"first_ids":["L1","L2","L3"],
 "cleared_after_clear":0,
 "second_ids":["L1","L2","L3"],
 "same":true,
 "raf":3709}
```
Load → clear → load reproduces **identical** `id|time|role|label` sets with **no
duplicates**. Loading replaces; it never merges.

All three templates load and measure against real data:

| template | dur | ticks before | ticks after | side | ratio | n |
|---|---|---|---|---|---|---|
| `open_drive_1320` | 20 | 4255 | 5649 | at | 3.5613 | 17 |
| `midday_peak` | 60 | 20584 | 4281 | after | 4.6113 | 17 |
| `settlement_ramp` | 16 | 4924 | 762 | after | 3.3667 | 17 |

`midday_peak`'s marker was **independently recomputed** from the payload: largest 1-min
tick move = 31.00 pts = 124 ticks at minute 828 = **13:48**. Matches the template.

No template line carries a `bar` object — templates are positions, roles and measure
spec, never data.

---

## 8. Definition of done

| # | condition | evidence |
|---|---|---|
| 1 | Both sections render 17 stacked panes on one page | §3 |
| 2 | Dragging a line moves it across all 17 panes at the same clock time | §4 |
| 3 | Lines carry roles; delimiter pair + marker produce a measurement | §4, §7 |
| 4 | The measurement is deterministic (same input → byte-identical) | §5 |
| 5 | Save produces state.json; a template reload restores the same lines | §6, §7 |
| 6 | The payload/state JSON validates against the schemas | §2, §6 |
| 7 | Nothing outside the scope fence was modified | `git status` shows only new dirs |

**All seven hold.**

---

## Caveats, stated plainly

1. **The 17-pane page's own sync was proven via the 4-pane probe**, not by dragging in
   the 17-pane window by hand. The code path is identical (`applyRange` + `sameRange`),
   and `ranges` shows all 17 equal, but a human drag on the real page is still worth
   doing once.
2. **`settlement_ramp` was defective on delivery** — its marker sat exactly on the
   closing delimiter, so `measure_interval` would have raised. Fixed by widening the
   half-open bound to 14:26; it now measures. Recorded rather than silently patched.
3. **The prototype reads bars + findings JSON directly.** `global_processed.duckdb` is
   untouched and still holds only the 12-1pm `section_findings` rows. Migration waits
   until the interaction is judged — that is deliberate (PLAN7 D14).
4. **Only two of six sections are wired.** 07-09, 09-10, 10-11 and 11-12 keep their
   existing JSON. A variant needs an emitter each, not a fork of the page.