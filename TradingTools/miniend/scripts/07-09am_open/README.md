# 07–09am Open

The quiet 7–9am NQ period. **All times UTC.** Half-open windows `[lo, hi)`.
Prices in POINTS, thresholds in TICKS.

**Read in this order:**

| # | File | What it gives you |
|---|---|---|
| 1 | **this file** | what exists and how to run it |
| 2 | `docs/INVENTORY.md` | every identifier, window, threshold, and the NOT-tracked table |
| 3 | `docs/FEATURE_MATRIX.md` | what to borrow from `shared/`, and what not to rebuild |
| 4 | `List_of_filters.md` | one line per filter, with its rate and confidence |
| 5 | `../REPLAY_PREDICTION_PROTOCOL.md` | **how we test a day we already know** — locked-clock prediction rules |

---

## The one command

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"

"$V" "$S/orchestrator/run_reports.py" --all
```

07–09am registers **5 runners**. A failed section never hides the others.

### Flags on the section's own command

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open
P="E:/1TradingApp/.venv/Scripts/python.exe"

"$P" run_section.py                 # full rebuild + reports + check
"$P" run_section.py --reports-only  # re-render from existing evidence
"$P" run_section.py --check         # verify only, exit 2 on drift
"$P" run_section.py --only soh      # one stage
"$P" run_section.py --date 2026-08-10   # per-session read, writes NO evidence
```

**`--date` is a read, not a rebuild.** Every stage in this section measures all
17 sessions — the published rates *are* the cross-session result — so a one-date
rebuild would replace the section's evidence with a 1-day denominator and make
every published rate wrong. `--date` instead runs the per-session tool
`event_french_market_v4.py` and prints, exactly as calling it by hand does.
Verified: evidence file checksums are unchanged after `--date`.

---

## What each script measures

| Script | Window | What it actually measures |
|---|---|---|
| **`scan_07_09am.py`** | 07:00–09:00, all sessions | Volume spikes and SMC structure breaks, whether they **coincide**, and how much of each leg is **consumed**. Cross-session. |
| **`event_french_market_v4.py`** | 06:45–07:50, one date | One named event: **buildup → peak → 15s resistance tag → coordinated sell**, plus a phase, confidence, and a `coverage` block. Tested by `tests/test_event_french_market_v4.py`. |
| **`volume_filter_scanner.py`** | parametrised | Volume expansion vs a trailing local baseline **and** a prior-hour baseline, kept only when it repeats on ≥3 distinct days. Searches; does not assume. |
| `study_tools.py` | — | Runs the two tools above across every valid session and aggregates. |
| `render_report.py` | — | Main report (`.md` + styled `.html`) from the raw snapshot. |
| `render_tools_report.py` | — | The two all-days evidence reports. |
| `detect_changes.py` | — | Diffs the new snapshot against the previous one. |

`scan_07_09am.py` borrows from `shared/` and never copies it:
`smc_structure` (breaks), `smc_events` (`MIN_LEG_BARS`, `LEG_RANGE_FRAC`),
`spike_recurrence` (recurrence), `consumption` (give-back).

---

## Run order — do not reorder

`scan` → `report` → `changes`, because each reads the previous one's output.

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open
P="E:/1TradingApp/.venv/Scripts/python.exe"

"$P" scan_07_09am.py        # -> findings/07-09am_scan.json
"$P" render_report.py       # -> reports/07-09am.md + .html
"$P" detect_changes.py      # -> reports/07-09am_changes.md
"$P" study_tools.py         # -> findings/07-09am_tools_study.json
"$P" render_tools_report.py # -> the two tool-named reports below
```

Single-date runs:

```bash
"$P" event_french_market_v4.py --date 2026-09-15
"$P" volume_filter_scanner.py --target 07:00,09:00 --baseline 06:00,07:00 \
                              --all-dates
```

---

## Population

**17 valid sessions**, 2026-07-30 → 2026-09-15. 2026-07-31, 08-05 and
08-11 are **excluded**: their bars rolled into 00:00–04:59, so they hold
overnight data, not an intraday session. Every rate is `/17` unless stated.

---

## Reports

| File | What it is |
|---|---|
| `reports/07-09am.html` | **the main report — start here** |
| `reports/07-09am.md` | same, plain text |
| `reports/07-09am_changes.md` | what moved since the last scan |
| `reports/07-09am_tool_event_french_market_v4__per_session.md` | `event_french_market_v4.py` across all 17 days |
| `reports/07-09am_tool_volume_filter_scanner__cross_day_volume.md` | `volume_filter_scanner.py` cross-day recurrence |
| `reports/07-09am_pre_london.md` | raw `event_french_market_v4.py` output, verbatim |

## `reports/sections/` — the PENDING worklist

`reports/07-09am.html` is finished. This section also generates **five more
reports** holding real evidence that is **not yet in the HTML**:

```text
report_start_of_hour.md
report_start_of_hour_all_sections.md
07-09am_tool_event_french_market_v4__per_session.md
07-09am_tool_volume_filter_scanner__cross_day_volume.md
07-09am_changes.md
07-09am_pre_london.md
```

So `reports/sections/` is a **worklist of what is NOT yet in the HTML**, split
one file per section, numbered, each file naming the script that produced it:

| # | section | from | rows already in HTML |
|---|---|---|---|
| 01 | `1. The anchor-tolerance ladder` | `report_start_of_hour.md` | 0/6 |
| 02 | `2. Linking the coin flip to volume` | `report_start_of_hour.md` | 0/4 |
| 03 | `3. What happens after the event` | `report_start_of_hour.md` | 0/2 |
| 04 | `4. Leg count` | `report_start_of_hour.md` | 0/7 |
| 05 | `5. The pre-anchor padding (:45 → :00)` | `report_start_of_hour.md` | 0/2 |
| 06 | `6. Per-day raw rows` | `report_start_of_hour.md` | 0/34 |
| 07 | `7. Limits — read before quoting any number above this` | `report_start_of_hour.md` | — |
| 08 | `Verdict at a glance` | `report_start_of_hour.md` | 0/6 |
| 09 | `1. Coverage` | `report_start_of_hour_all_sections.md` | 0/6 |
| 10 | `2. Tolerance ladder, all six anchors` | `report_start_of_hour_all_sections.md` | 0/6 |
| 11 | `3. Do the hours relate to each other?` | `report_start_of_hour_all_sections.md` | 0/11 |
| 12 | `4. The one contrast that is real` | `report_start_of_hour_all_sections.md` | 0/2 |
| 13 | `5. Per-anchor detail` | `report_start_of_hour_all_sections.md` | 0/6 |
| 14 | `6. Limits` | `report_start_of_hour_all_sections.md` | — |
| 15 | `Clusters` | `reports/07-09am_changes.md` | — |
| 16 | `Event totals` | `reports/07-09am_changes.md` | 0/6 |
| 17 | `Interpretation rules` | `reports/07-09am_changes.md` | — |
| 18 | raw `event_french_market_v4.py` output | `reports/07-09am_pre_london.md` | — |
| 19 | `Interpretation limits` | `reports/07-09am_tool_event_french_market_v4__per_session.md` | — |
| 20 | `What each tool measures` | `reports/07-09am_tool_event_french_market_v4__per_session.md` | 0/1 |
| 21 | `How to read this` | `reports/07-09am_tool_volume_filter_scanner__cross_day_volume.md` | — |
| 22 | `Recurring spike areas` | `reports/07-09am_tool_volume_filter_scanner__cross_day_volume.md` | 0/22 |
| 23 | `Pre-London scanner — 06:45–07:50 UTC` **PARTIAL** | `reports/07-09am_tool_event_french_market_v4__per_session.md` | 2/19 |

Filenames carry the number, the producing script, and the section title, e.g.
`reports/sections/06_scan_start_of_hour__6_Per_day_raw_rows.md`.

### Already-promoted content is NOT proposed again

```text
reports/sections/90_already_in_html/
```

Anything already fully present in the HTML is written there instead, headed
**ALREADY IN `reports/07-09am.html`** — readable in one place, never proposed
a second time. Currently one section lives there:
`reports/sections/90_already_in_html/24_volume_filter_scanner__Method_and_denominators.md`.

### Status meanings

| Status | Meaning |
|---|---|
| **PENDING** | not in the HTML yet — decide whether to add it |
| **PARTIAL** | some table rows are already there — add only the missing ones |
| **PROMOTED** | fully in the HTML — reference only, moved to the appendix |
| **UNKNOWN** | nobody classified it — `--check` fails until you do |

```bash
"$P" render_pending_sections.py           # regenerate the worklist
"$P" render_pending_sections.py --check   # list it; exit 2 on UNKNOWN
```

Classification lives in `IDENTS` in `render_pending_sections.py`. Adding a new
report section there is how you tell the worklist whether it belongs in the
HTML.

---

## Findings (machine-readable, regenerated every run)

| File | Holds |
|---|---|
| `findings/07-09am_scan.json` | every spike, break, cluster and consumption figure |
| `findings/07-09am_scan.prev.json` | the previous scan, for drift detection |
| `findings/07-09am_tools_study.json` | per-session aggregates of both tools |
| `findings/07-09am_volume_scanner.json` | frozen scanner reference, used for drift |

---

## What the data says — and what it does not

**Real:** volume spikes and structure breaks **coincide more than chance**
(p=0.024), and the median significant leg gives back **100%** of its range.

**Not established:** *when* spikes happen. The best minute is
indistinguishable from random placement (P=0.977). Volume timing is a
**dead filter** in this section. Direction from a break alone is chance, and
BEAR breaks were inverted. Consumption says nothing about which way to trade.

**Suspect:** any perfect rate at 07:00, 08:00 or 09:00. Those are data
boundaries. 07:29–07:31 (16/17) is the strongest candidate that is **not**
one.

**n=17** — descriptive only. No recurrence claim until n≥30.

---

## Retired 2026-09-30

`.retired/20260930_035333/` — recoverable, not deleted.

| Retired | Why |
|---|---|
| `early_london_measurement.py` | 4 of 5 windows duplicated `market_features_30m`, which already covers 06:00–13:00 across 17 sessions with the same net/range/path/efficiency/volume fields |
| `early_london_adapter.py` | adapter for the above |
| `event_measurer.py` | verified byte-identical to `event_french_market_v4.py` |
| `run_section.py` | superseded by `scan_07_09am.py` |
| 2 test files | covered the retired tools |

**Gap closed 2026-10-01.** `tests/test_event_french_market_v4.py` — 48 tests,
no database required. It pins the four defects that were silently wrong:

| Defect | Symptom | Fix |
|---|---|---|
| `post_peak_stall_min` | ~344,000 "minutes" (cross-date subtraction) | within-day minute offset |
| resistance trailing baseline | inclusive end → the `07:16:00` bar sat in its own baseline | half-open `[07:11, 07:16)` |
| `aggregate()` | `KeyError` on a day with no measurable buildup | `.get()` + type check |
| CLI | malformed `--date` died in a DuckDB traceback | `DATE_RE`/`TIME_RE` guards, exit 2 |

Coverage is now reported per session (`COMPLETE`/`PARTIAL`/`MISSING` with
expected/observed/missing/duplicate counts) and rates carry a numeric
denominator. All 17 valid sessions read `COMPLETE`.

---

## Conventions

Reports are **generated, never hand-edited**. The Markdown is a projection of
the JSON in `findings/`; if a number looks wrong, change the scan, not the
report. Generated findings are not business truth.
