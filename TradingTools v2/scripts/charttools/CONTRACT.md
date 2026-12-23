# CONTRACT.md — the schemas

Four artifacts, three of them JSON. This is the interface between page, agent and
Python. **If two of these disagree, the schema wins and the code is wrong.**

| artifact | shape | owner |
|---|---|---|
| **payload** | section chart data, one per section | the section's `chart/` emitter |
| **state** | what the user dragged + optional results | `spike_chart.html` |
| **template** | state minus runtime fields, plus `name` | `charttools/templates/` |
| **measurement** | the numbers | `contract/measure.py` |

**Note (2026-12-23):** `charttools/templates/` is currently absent on disk. The page's template
fetches (`../templates/<file>`) log a warning per file and the template picker stays empty; the
page still renders the inline payload.

---

## 1. Payload — `miniend.chart_payload/1`

Emitted by each section's `build_*_payload.py` (1-230pm also keeps the legacy `chart/build_1230_chart.py`). Read-only to `charttools/`.

```json
{
  "schema": "miniend.chart_payload/1",
  "section": "1-230pm_open",
  "instrument": "NQ",
  "window": {
    "minutes_of_day": [780, 870],
    "utc": ["13:00", "14:30"],
    "half_open": true,
    "expected_bars": 90
  },
  "spike_rule": {
    "x": 2.0,
    "baseline": "hour_slot",
    "scope": "cross-day leave-one-out mean of the SAME clock minute on other days"
  },
  "sessions": 17,
  "focus": "2026-09-15",
  "minutes": [780, 781, "…", 870],
  "dropped": ["open/high/low (no panel draws them)"],
  "series": [
    {
      "date": "2026-07-30",
      "bars": 90,
      "close":   [23500.25, "…"],
      "volume":  [1840, "…"],
      "spike_minutes": [790, 812]
    }
  ]
}
```

### Invariants (enforced by `contract/payload_contract.py`)

1. the 10 required top-level keys above, plus only the documented optional top-level keys (`OPTIONAL_TOP_KEYS` in `payload_contract.py`: `bands`, `events`, `families`, `family_counts`, `family_summary`, `sources_missing`, `ratio`)
2. `schema == "miniend.chart_payload/1"`
3. `len(minutes) == window.expected_bars + 1` — both window ends are present
4. `sessions == len(series)`
5. every series has exactly `{date, bars, close, volume, spike_minutes}`
6. `len(close) == len(volume) == len(minutes)` — nulls are gaps, not missing bars
7. `series[i].bars == count of non-null closes`
8. every `spike_minutes` entry is a member of `minutes`
9. every non-null close sits on the **0.25 grid** (NQ tick; measured 0/19,161 off-grid)
10. `spike_rule` has `x` and `baseline`
11. size **< 250 KB** target, **400 KB** hard fail

### The `minutes` trick

Minutes are stored **once**, top-level, not per bar. Every session in a window shares
the same 91 clock minutes, so `close[i]` belongs to `minutes[i]`. This is why 17×91
bars is 24.5 KB rather than 300 KB.

### `baseline` is load-bearing

`hour_slot` (cross-day, leave-one-out) and `trailing` (rolling N-bar) answer different
questions:

| baseline | answers | failure mode |
|---|---|---|
| `hour_slot` | "is this minute big **for its time of day**?" | structural, robust |
| `trailing` | "is this minute big **right now**?" | collapses at session boundaries; manufactures round-hour spikes |

A trailing-baseline spike at a round hour is **not** a market event. The payload
carries the field so the chart can render them differently, and `measure.py` copies it
into every measurement.

---

## 2. State — `miniend.state/1`

Written by the page (POST or download). This is what the agent reads.

```json
{
  "schema": "miniend.state/1",
  "generated_at_utc": "2026-11-16T05:56:33Z",
  "section": "1-230pm_open",
  "days": ["2026-07-30", "…", "2026-09-15"],
  "lines": [
    {
      "id": "L1",
      "t": "13:20",
      "role": "delimiter",
      "label": "leg start",
      "bar": { "ts": "2026-09-15T13:20:00Z", "close": 29432.25, "volume": 1840 }
    },
    { "id": "L2", "t": "13:40", "role": "delimiter", "label": "leg end" },
    { "id": "L3", "t": "13:30", "role": "marker",    "label": "peak" }
  ],
  "measure": { "between": ["L1", "L2"], "peak": "L3", "unit": "ticks" },
  "measurements": { "m1": { "…": "…" } }
}
```

### `role` is load-bearing

Without it, three lines are three decorations. With it, the machine knows
*"L1 and L2 delimit, L3 is the extremum inside them"* — which is the user's sentence.

| role | meaning |
|---|---|
| `delimiter` | bounds an interval |
| `marker` | extremum / point of interest |
| `reference` | a level or event (round hour, session open) |

Closed set. Extensible, but adding a role means adding its measurement semantics.

### `days` is the answer to "which dates do I query?"

No DOM inspection, no "what's visible" inference. The user picked the days, they are in
the file, the agent queries exactly those.

### `bar` — D16

Every line carries its resolved bar `{ts, close, volume}` from the **focus** session,
so the state file is self-contained. `days[]` is in the same file, so re-querying stays
possible when you want the other 16.

---

## 3. Template — same schema, minus runtime, plus `name`

A template **is** a state file. Not a second format.

| field | state | template |
|---|---|---|
| `schema` | `"miniend.state/1"` | `"miniend.state/1"` ← same |
| `name` | absent | **present** |
| `section` | yes | yes |
| `days` | yes | yes |
| `lines` | yes | yes |
| `measure` | yes | yes |
| `generated_at_utc` / `saved_at_utc` | yes | **no** |
| `measurements` | after a run | **no** |
| `bar` on a line | yes | **no** — templates are positions, not data |

**Why one schema:** one parser, no drift; a template cannot diverge from what the tool
actually produces. Both stay readable in a text editor.

**Loading a template replaces the line set, never merges.** Duplicate lines make
"which peak did you mean" ambiguous.

The three shipped templates (not present on disk as of 2026-12-23 — `charttools/templates/` is absent, so each fetch logs a warning):

| file | interval | marker |
|---|---|---|
| `open_drive_1320.json` | 13:20 → 13:40 | 13:30 `peak` |
| `midday_peak.json` | 13:00 → 14:00 | 13:48 `peak` (largest 1-min tick move) |
| `settlement_ramp.json` | 14:10 → 14:26 | 14:25 `settlement ramp` |

`settlement_ramp`'s end is **14:26**, not 14:25: the interval is half-open, so 14:25
(the ramp itself) must be *interior* to be measurable. Widening the bound was chosen
over moving the marker, because the ramp's last minute really is 14:25.

---

## 4. Measurement — the Python output

`contract/measure.py`:

```python
measure_interval(bars_by_date, lines, measure_spec) -> dict
```

Returns `{"m1": {...}, "m2": {...}}` — always keyed by measurement id, even for one,
so callers never branch on shape.

```json
{
  "m1": {
    "duration_min": 20,
    "ticks_before_peak": 4255,
    "ticks_after_peak": 5649,
    "side_of_peak": "at",
    "peak_ratio_vs_interval": 3.5613,
    "baseline": "hour_slot",
    "n_dates": 17
  }
}
```

### Definitions (locked — do not "improve" silently)

| field | definition |
|---|---|
| `TICK` | `0.25` — NQ tick |
| tick move | `abs(close[i] - close[i-1]) / 0.25` |
| interval | **half-open** `[a, b)` — the bar at `b` contributes nothing |
| `ticks_before_peak` | Σ tick moves over `[a, peak)` |
| `ticks_after_peak` | Σ tick moves over `[peak, b)` |
| `side_of_peak` | `sign(peak − midpoint)` → `before` / `after` / `at` |
| `peak_ratio_vs_interval` | max move ÷ mean move in `[a,b)`; `None` if flat |
| aggregation | ticks **summed**, duration/ratio **averaged**, `n_dates` counted |

### Purity

Same input → **byte-identical** output. Dates walked in `sorted()` order, fixed key
insertion order, floats rounded to 4 dp, inputs normalised into fresh dicts. Tested.

### Errors

`ValueError` on: unknown line id, fewer than 2 delimiters, reversed/empty interval,
non-numeric or NaN close, stamp off the minute axis, peak outside `[a,b)`, duplicate id,
bad `HH:MM`, no date spanning the interval.

---

## 5. Where the boundary sits

```
section owns            charttools owns
─────────────           ───────────────
window                  rendering
bars                    line geometry
spike evidence          measurement arithmetic
its emitter             state/template schema
```

A number appears **first** in the payload, then in `measure.py`'s output. It never gets
recomputed in the page.

## 6. Versioning

`miniend.state/1` is a promise. When it becomes `/2`, every saved template must still
load. Cheapest fix: the loader accepts `/1` and `/2` and upgrades in memory — never
rewrite a user's template file.

No `/1` file exists in the wild yet, so this is cheap now and expensive later.