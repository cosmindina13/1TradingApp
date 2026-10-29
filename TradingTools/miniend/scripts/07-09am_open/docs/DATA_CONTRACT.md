# 07–09am DATA CONTRACT

**Status: AS-BUILT | as-of 2026-10-26**

This section has exactly one machine authority and one rendered projection of it.
Everything else in `findings/` is scoped evidence. This file exists so that no
reader has to reconstruct that from three documents.

**All times UTC.** Half-open windows `[lo, hi)`. Prices in POINTS, thresholds in TICKS.

---

## 1. Authority

| File | Authority over |
|---|---|
| `findings/07-09am_scan.json` | **the section scan** — spikes, breaks, coincidence, consumption, 07:00–09:00 |
| `findings/07_00am_opening.json` | the **07:00 opening window only** (06:55–07:15) |
| everything in `reports/` | **nothing** — it is a projection of the above, generated every run |

If two files disagree, the JSON in §1 wins and the report is wrong by definition.

## 2. Layout

| Directory | Holds | Rule |
|---|---|---|
| `findings/` | JSON evidence, regenerated every run | **never hand-edited** |
| `reports/` | rendered output (`.md` + `.html`) | **never hand-edited**; regenerate instead |
| `chart/` | one generated `.html` overlay | never hand-edited; exactly one chart |
| `tests/` | pins frozen behaviour (161 tests) | a failure here means evidence moved |

## 3. Producer → artifact → consumer

| Producer | Artifact | Consumer |
|---|---|---|
| `pipelines/scan_07_09am.py` | `findings/07-09am_scan.json` | `renderers/render_report.py` |
| `pipelines/scan_07_00am_opening.py` | `findings/07_00am_opening.json` | `renderers/render_07_00am_opening_index.py` |
| `pipelines/study_tools.py` | `findings/07-09am_tools_study.json` | `renderers/render_tools_report.py` |
| `pipelines/scan_start_of_hour.py` | `findings/start_of_hour.json` | `renderers/render_start_of_hour_report.py` |
| `pipelines/scan_start_of_hour.py` | `findings/start_of_hour_all.json` | `renderers/render_all_sections_report.py` |
| `tools/measure_0716_spike_event.py` | `findings/0716_spike_event.json` | `renderers/render_tools_report.py` |
| `tools/measure_event_extension.py` | `findings/event_extension_0830.json` | `renderers/render_tools_report.py` |
| `pipelines/render_pre_london_report.py` | `findings/pre_london_latest.json` | (evidence only, no report) |

## 4. Invariants

1. Half-open windows `[lo, hi)`; **UTC only**, never converted.
2. Prices in POINTS, thresholds in TICKS.
3. Every published rate ships **n/N** with N = **17**. The three rollover dates
   (2026-07-31, 08-05, 08-11) are **excluded**, not missing.
4. A report may read only the artifact named for it in §3. No cross-reading.
5. **No stage may read `reports/`.** The dependency runs one way: pipeline → findings → renderer.
6. A renderer skips a section when its snapshot is missing rather than printing an empty table.
7. `run_section.py --date` is a **read**: it writes no evidence (verified by checksum).

## 5. Rollback

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open
P="E:/1TradingApp/.venv/Scripts/python.exe"

rm findings/*.json reports/*.md reports/*.html   # evidence + projections
"$P" run_section.py                              # rebuild everything
"$P" run_section.py --check                      # exit 2 on drift
```

`findings/` and `reports/` are **disposable**. Deleting them loses no measurement —
only the time to recompute. `docs/` and `render_parts/` are **not** disposable.

## 6. What this contract does NOT cover

| Out of scope | Owner |
|---|---|
| `../shared/` (spike recurrence, smc, consumption, coverage) | shared layer, above this section |
| `../30min_map_prototype/` | external; a candidate input, deliberately not adopted — see `docs/GRADER_BASELINE.md` |
| `../orchestrator/` | cross-section runner |
| the DuckDB source itself (`bars_1min`) | `replaydata.duckdb`, read-only from here |

`../shared/query.py` **exists** and reads derived feature tables — it is not a
`bars_1min` loader. Bar loading is still ad-hoc per script; extend that module
rather than creating a second one.
