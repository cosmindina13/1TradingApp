# 07–09am Open

**Status: AS-BUILT | as-of 2026-11-19**

The quiet 7–9am NQ period. **All times UTC.** Half-open windows `[lo, hi)`.
Prices in POINTS, thresholds in TICKS.

**Evidence authority:** authority = `findings/07-09am_scan.json`; every `reports/*` file is a projection; `findings/07_00am_opening.json` is the authority for the opening window only.

**Window:** nominal 07:00–09:00, measured **06:45–09:15** (±15 min buffer, because a
major event usually sits at an hour boundary and the buffer is what lets a reader
interpret what happened around it). The buffer is applied at render/scan time;
`shared/window_registry.py` stores the nominal value.

## Read in this order

| # | File | What it gives you |
|---|---|---|
| 1 | **this file** | what exists, how to run it, which report to open |
| 2 | `docs/REPORT_INDEX.md` | the single section doc: every report + its producer, every finding, and the verified facts in §6 |

**That is the whole list — two files.** `DATA_CONTRACT.md`, `INVENTORY.md`,
`FEATURE_MATRIX.md`, `LIST_OF_TOOLS.md` and `GRADER_BASELINE.md` were retired
2026-11-19 (stale, duplicating root docs, or superseded). Their load-bearing
content is in `REPORT_INDEX.md` §6 and in root `docs/`.

### When you change something in this section, update the root docs

Documentation is **consolidated at the root** (`../docs/`), not duplicated per
section. Most sections are thin windows over the same `shared/` tools, so a fact
about a shared tool belongs where the tool lives. This section owns exactly one
doc — `docs/REPORT_INDEX.md` — and that is deliberate.

| If the change is… | update |
|---|---|
| a new/retired report, or a stage added to `run_section.py` | **this section**: `docs/REPORT_INDEX.md` §1 + §4 |
| a new verified rate or a fact that must not be re-derived | **this section**: `docs/REPORT_INDEX.md` §6 |
| about a `shared/` tool (new function, changed behaviour, retirement) | **root**: `../docs/FEATURE_MATRIX.md` |
| a new/changed module, script or data source anywhere | **root**: `../docs/INVENTORY.md` |
| a tool's state (`ACTIVE` / `SHIM` / `MIGRATION`) | **root**: `../docs/SECTION_FILE_STRUCTURE.md` §tools |

After any doc or stage change, run **both** gates — they check different things
and either one alone will miss a regression:

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts
P="E:/1TradingApp/.venv/Scripts/python.exe"
"$P" 07-09am_open/run_section.py --check   # report freshness (exits 2 on drift)
"$P" tools/section_meta.py --check         # doc + stage metadata (exits 1)
```

`section_meta.py --check` is the one that catches a missing required doc or a
stale `section.meta.json`. If it reports this section as `no` / blocked, the fix
is almost always `section_meta.py --write --only 07-09am_open` after correcting
the underlying doc.

Cross-section authority lives one level up:
`../docs/FEATURE_MATRIX.md` (shared-vs-owned) · `../docs/INVENTORY.md`
(module + data-source map) · `../docs/RESULT_CONTRACT.md` (evidence contract) ·
`../docs/SECTION_FILE_STRUCTURE.md` (canonical layout, incl. `tools/` states) ·
`../docs/SECTION_TEMPLATE.md` (the doc rule itself).

---

## The one command

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open
"E:/1TradingApp/.venv/Scripts/python.exe" run_section.py
```

07–09am registers **9 renderers** + **1 gate**: 3 local reports + 6 shared-tool
reports, plus the `coverage` stage, which writes `section_findings` rows and gates
the build instead of printing a page (`shared_coverage.md` retired 2026-11-22).
`report_start_of_hour.md` is now the ONE start-of-hour report at eight anchors
07:00–14:00 — `events_general.md` was merged into it the same day. Its §2b
carries the **opening shape + resistance/flow** measurement, promoted out of
`09-10am_open` on 2026-11-26 and now shared by every anchor
(`shared/opening_shape.py`, stage `opening_shape`).
A failed stage never hides the others.

**Where things live.** `07-09am_open/findings/` holds the machine evidence — JSON,
regenerated every run, never hand-edited. `07-09am_open/reports/` holds the rendered
projection of it (`.md` + `.html`), also generated. Nothing else in this section is
evidence.

### Flags on the section's own command

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open
P="E:/1TradingApp/.venv/Scripts/python.exe"

"$P" run_section.py                 # full rebuild + reports + check
"$P" run_section.py --reports-only  # re-render from existing evidence
"$P" run_section.py --check         # verify only, exit 2 on drift
"$P" run_section.py --only soh      # one stage (all eight anchors)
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
| **`pipelines/scan_07_09am.py`** | 07:00–09:00, all sessions | Volume spikes and SMC structure breaks, whether they **coincide**, and how much of each leg is **consumed**. Cross-session. |
| **`tools/event_french_market_v4.py`** | 06:45–07:50, one date | One named event: **buildup → peak → 15s resistance tag → coordinated sell**, plus a phase, confidence, and a `coverage` block. Tested by `tests/test_event_french_market_v4.py`. |
| **`tools/volume_filter_scanner.py`** | parametrised | Volume expansion vs a trailing local baseline **and** a prior-hour baseline, kept only when it repeats on ≥3 distinct days. Searches; does not assume. |
| `pipelines/study_tools.py` | — | Runs the two tools above across every valid session and aggregates. |
| `tools/measure_0716_spike_event.py` | 07:16–07:19, all sessions | The spike tag measured **inside its own perimeter** → `findings/0716_spike_event.json`. |
| `tools/measure_event_extension.py` | 06:45–08:30, all sessions | What happens **after** the tool stops at 07:50 → `findings/event_extension_0830.json`. |
| `renderers/render_report.py` | — | Main report (`.md` + styled `.html`). Thin orchestrator; sections in `render_parts/report_parts_main/`. |
| `renderers/render_tools_report.py` | — | Per-session evidence report. Thin orchestrator; sections in `render_parts/report_parts/`. |

### Renderers are orchestrators, not scripts

Both renderers were single files until 2026-10-02 and were split, because
reordering a large file by editing line ranges destroyed verified content —
once 570 lines and six whole sections. The rule now:

| directory | owns |
|---|---|
| `common.py` | the **numbers** and the shared helpers |
| `*_*.py` | the **wording**, one report section each |
| `ORDER` in the renderer | the **order** |

To reorder or hide a section, edit `ORDER`. Nothing else can break.

| renderer | owns package | package holds |
|---|---|---|
| `renderers/render_report.py` | `render_parts/report_parts_main/` | the section report — `reports/07-09am.html` + `.md` |
| `renderers/render_tools_report.py` | `render_parts/report_parts/` | the per-session evidence report |

**One owner per package.** The two packages are not duplicates and must not be
merged: each has its own `common.py` holding that report's numbers, and merging
them back into one file is the exact edit that deleted 570 lines twice.

`scan_07_09am.py` borrows from `shared/` and never copies it:
`smc_structure` (breaks), `smc_events` (`MIN_LEG_BARS`, `LEG_RANGE_FRAC`),
`spike_recurrence` (recurrence), `consumption` (give-back).

---

## Run order — do not reorder

`scan` → `report` → `changes`, because each reads the previous one's output.

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open
P="E:/1TradingApp/.venv/Scripts/python.exe"

"$P" pipelines/scan_07_09am.py        # -> findings/07-09am_scan.json
"$P" renderers/render_report.py       # -> reports/07-09am_spike_measurements.md + .html
"$P" pipelines/study_tools.py         # -> findings/07-09am_tools_study.json
"$P" tools/measure_0716_spike_event.py   # -> findings/0716_spike_event.json
"$P" tools/measure_event_extension.py    # -> findings/event_extension_0830.json
"$P" renderers/render_tools_report.py # -> the per-session report
```

Both renderers skip a section when its snapshot is missing rather than
printing an empty table, and the Contents says so.

Single-date runs:

```bash
"$P" tools/event_french_market_v4.py --date 2026-09-15
"$P" tools/volume_filter_scanner.py --target 07:00,09:00 --baseline 06:00,07:00 \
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
| `reports/07-09am_spike_measurements.md` | same, plain text |
| `reports/07-09am_large_event_french_market_v4.md` | `tools/event_french_market_v4.py` across all 17 days |
| ~~`reports/07_00am_opening_index.md`~~ | the 07:00 opening index, every known figure |
| `reports/report_start_of_hour.md` | start-of-hour, all eight anchors 07:00-14:00 — the one report |

Every rate ships **n/N**. The Markdown is a **projection** of the JSON in
`findings/` — change the scan, never the report.

### `reports/sections/` was removed 2026-10-10

There used to be a numbered **split** of these same reports, one file per
section, generated by `render_pending_sections.py` and presented as a
worklist of "what is not in the HTML yet". Both the folder and that
generator are gone.

It was deleted after a measured check, not on suspicion:

| Check | Result |
|---|---|
| lines in the source reports | 3,477 |
| lines across all 21 split sections | 391 |
| lines **not** already present in their source | **0** |

Every apparent difference was the generator's own metadata header or
table-separator whitespace. The folder was a **pure projection** of reports
that already exist, so it duplicated content without adding evidence.

**Consequence:** content that was not in `reports/07-09am.html` is simply not in
it. If a section needs promoting, promote it in the HTML directly — there is no
longer a numbered worklist tracking that. The generator and its test were
removed with the folder, and `run_section.py` no longer regenerates or
freshness-checks it.

---

## Findings (machine-readable, regenerated every run)

| File | Holds |
|---|---|
| `findings/07-09am_scan.json` | every spike, break, cluster and consumption figure |
| ~~`findings/07-09am_scan.prev.json`~~ | the previous scan, for drift detection |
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

## 30-minute grader — a complete feature

`../shared_features/` grades every 30-minute block **07:00–13:00 UTC**
across all 17 sessions. It is **built and available**, not a prototype to be
adopted later: it is measured, documented, and readable with **no rescan**.

| What | Where |
|---|---|
| the grader and its scanners | `../shared_features/` |
| this section's four blocks (07:00, 07:30, 08:00, 08:30) | all present and verified |

**What it is good for:** answering *"was this block ordinary today?"* by
comparing a session's `net_ratio` against that block's own median.

**What it is not:** a direction call. Its own continuation test reads **51.3%**
against a null p95 of **56.7%** — inside noise. It is a **filter**, not an edge.

The grader is a **candidate input, deliberately NOT adopted** as a section
deliverable. Its baseline numbers are not published in this section's reports;
read the prototype's own docs before writing any filter that uses it.

---


---


## Conventions

Reports are **generated, never hand-edited**. The Markdown is a projection of
the JSON in `findings/`; if a number looks wrong, change the scan, not the
report. Generated findings are not business truth.

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `findings/07-09am_scan.prev.json` | never existed in any commit |
| `reports/07_00am_opening_index.md` | retired in `c77d549` (2026-11-19) |
