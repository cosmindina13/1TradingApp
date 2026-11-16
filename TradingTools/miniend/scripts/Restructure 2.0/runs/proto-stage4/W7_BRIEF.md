# W7 brief — templates (the LAST build task)

Dispatch: 1 subagent. Gate is a CDP read from a visible window (recipe in W5 brief).

---

## Context to pass verbatim

PROJECT: E:/1TradingApp — a trading-analysis tool. Windows host; bash (git-bash/MSYS).
Use POSIX syntax and forward-slash paths for native tools.

PYTHON: E:/1TradingApp/.venv/Scripts/python.exe (NOT bare `python`).

### Paths
```
EDIT (one file):
  E:/1TradingApp/TradingTools/miniend/scripts/charttools/pages/spike_chart.html

CREATE (directory + 3 files):
  E:/1TradingApp/TradingTools/miniend/scripts/charttools/templates/
      open_drive_1320.json
      midday_peak.json
      settlement_ramp.json

READ (already built, do not edit):
  charttools/contract/measure.py        (measure_interval, bars_from_series)
  charttools/pages/spike_chart.html     (the page you are extending)
  charttools/state/state.json           (a real saved state, 1351 B — the format reference)
  charttools/tools/cdp_eval.py          (reads a live page)
```

### WHAT A TEMPLATE IS (locked — D9, D10)
**One schema for state and templates: `miniend.state/1`.** A template is a state file
with a `name` and without `measurements`.

| field | state.json | template |
|---|---|---|
| `schema` | `"miniend.state/1"` | `"miniend.state/1"` ← **same** |
| `name` | absent | **present** (e.g. `"open_drive_1320"`) |
| `section` | yes | yes |
| `days` | the 17 dates | the 17 dates (informational — a template is positions, not data) |
| `lines` | yes | yes |
| `measure` | yes | yes |
| `generated_at_utc` / `saved_at_utc` | yes | **no** (a template is not an event) |
| `measurements` | after a run | **no** |

**Why one schema:** one parser, no drift, and a template can never diverge from what
the tool actually produces. Both are readable in a text editor.

**A template is positions + roles + measure spec, NEVER data.** No closes, no volumes,
no `bar` objects. If a template contains a `bar`, that is a bug.

### WHAT TO BUILD

**1. `charttools/templates/` with three real templates** (valid JSON, `miniend.state/1`,
no `bar` keys on the lines):

- `open_drive_1320.json` — name `open_drive_1320`, two delimiters at `13:20` / `13:40`
  and a marker at `13:30`, label `peak`. This is the user's own worked example.
- `midday_peak.json` — delimiters `13:00` / `14:00`, marker at the window's largest
  tick move. Compute the minute from the payload (`series[focus].close`) rather than
  guessing; note in a `note` field how it was derived.
- `settlement_ramp.json` — delimiters `14:10` / `14:25`, marker at `14:25`. The
  settlement ramp is a known structural artifact (1.65× the body, >1.5× on 11/17
  dates) so it is worth having as a named reference.

**2. In the page:**
- a `<select id="template">` populated from a manifest array at the top of the module:
  ```js
  const TEMPLATE_FILES = ['open_drive_1320.json', 'midday_peak.json', 'settlement_ramp.json'];
  ```
  fetch each from `/charttools/templates/<file>` (over http; the page is always served).
  If a fetch fails, log it and continue with the rest — never break the page.
- **loading a template REPLACES the line set, never merges.** Duplicate lines make
  "which peak did you mean" ambiguous. Clear first, then add.
- a "Save as template" button: prompts for a name (or uses a text input), then downloads
  `<name>.json` via the Blob pattern already in `save()`.

**3. Refactor the existing code minimally to make loading possible.** The page already
has `createLine({t, role, label})` and `removeLine(rec)` and `lines[]`. You need one
function:
```js
function loadLines(lineSpecs) { /* clear all, then createLine each, then scheduleState() */ }
```
Expose it for testing: `window.__miniend.loadTemplate = (name) => ...` returning the
loaded line ids, and `window.__miniend.templates = () => <available names>`.

### HOW TO VERIFY (must actually run)
Chrome visible + CDP, exactly as in the W5 brief:
```bash
"C:/Program Files/Google/Chrome/Application/chrome.exe" --remote-debugging-port=9333 \
  --user-data-dir="C:/Users/cosmin/AppData/Local/Temp/cdp_w7" --no-first-run \
  --window-size=1500,1100 \
  "http://127.0.0.1:8765/charttools/pages/spike_chart.html"
```
Then:
```bash
python charttools/tools/cdp_eval.py "JSON.stringify(window.__miniend.templates())"
python charttools/tools/cdp_eval.py "JSON.stringify(window.__miniend.loadTemplate('open_drive_1320'))"
python charttools/tools/cdp_eval.py "JSON.stringify(window.__miniend.lines())"
python charttools/tools/cdp_eval.py "JSON.stringify({raf: window.__rafCount, verdict: window.__linesVerdict})"
```

**THE ROUND-TRIP TEST — this is the gate:**
1. load `open_drive_1320` → record the lines
2. clear all lines → assert 0
3. load it again → assert the SAME lines at the SAME times, and **no duplicates**
4. assert `raf > 0` (else the run is invalid — say so, don't claim a pass)

Also confirm no template line carries a `bar` key:
```bash
python charttools/tools/cdp_eval.py "JSON.stringify(window.__miniend.lines().map(l=>l.id))"
# and check the fetched JSON has no 'bar' anywhere
```

### SCOPE FENCE
Create/edit ONLY:
- `charttools/pages/spike_chart.html`
- `charttools/templates/*.json` (3 new files)

Do NOT modify: `charttools/contract/**`, `charttools/vendor/**`, `charttools/tools/**`,
`charttools/serve.py`, any section dir. Do NOT git commit.

### FINISH WITH
```
VERIFIED:
  <exact commands run>
  <real output, verbatim>
  raf_frames: <n>            (MUST be > 0)
  templates_available: <list>
  round_trip: <same lines after reload? yes/no>
  duplicates: <none | list>
  files_written: <paths>
```
A truthful FAIL beats a false PASS.

---

## Why this is last

W8 (acceptance) needs every stage green, so W7 must land first. W7 is the final
*build* task; W8 is documentation of evidence already collected.