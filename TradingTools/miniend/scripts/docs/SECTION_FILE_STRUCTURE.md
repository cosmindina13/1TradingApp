# SECTION FILE STRUCTURE — the canonical map

**Location:** `TradingTools/miniend/scripts/`
**Created:** 2026-10-01
**Purpose:** one place that says what every folder is, which one owns it, how it
runs, and what it must never contain. Read this before adding a script or
wondering "which folder owns this question?"

**Verified against the filesystem on 2026-10-01** — every runner listed here
executed and reported OK, and every file path resolves.

---

## 1. The one rule

> **A section owns a QUESTION. `shared/` owns a MEASUREMENT.**

If two sections would answer it the same way, it belongs in `shared/`. If only
one section cares, it stays in that section. Copying a detector into a second
section is the failure mode this layout exists to prevent.

---

## 2. Top level

```text
scripts/
├── docs/                  ← THIS FILE lives here, plus the contracts
├── shared/                ← 16 clock-free measurement modules (import, never copy)
├── orchestrator/          ← the ONLY cross-section driver
├── tools/                 ← feature-table builders (data layer, not research)
├── tests/                 ← scripts-level tests for shared/ + tools/
├── findings/              ← cross-section output, NOT a section
│
├── 07-09am_open/          ← session 07:00–09:00 UTC
├── 09-10am_open/          ← session 09:00–10:00 UTC
├── 10-11am_open/          ← session 10:00–11:00 UTC
├── 11-12am_open/          ← session 11:00–12:00 UTC
├── 12-1pm_open/           ← session 12:00–13:00 UTC
│
└── shared_features/         ← the 30-minute feature product (see §6)
```

**`findings/` is not a section.** It holds `orchestrator/` and
`volume_regime/` output. Nothing should be built there.

---

## 3. The five trading sections

All five are identical in shape. Every one has exactly one `run_section.py`
at its root, and every one has been run green.

| Section | Window (UTC) | Root scripts | Subfolder-owned | Report runners |
|---|---|---|---|---|
| `07-09am_open` | 07:00–09:00 | 12 | — | **5** |
| `09-10am_open` | 09:00–10:00 | 14 | — | 1 |
| `10-11am_open` | 10:00–11:00 | 5 | — | 1 |
| `11-12am_open` | 11:00–12:00 | **0** | **5 event folders** | 1 |
| `12-1pm_open` | 12:00–13:00 | **0** | **2 event folders** | 2 |

> **A section with 0 root scripts is not broken.** `11-12am_open` and
> `12-1pm_open` keep every detector inside an `event_*` subfolder, and
> `run_section.py` sits at the root anyway so a live user still needs to know
> only ONE command. That is the whole point of the single-command rule.

### Running a section

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"

"$V" "$S/orchestrator/run_reports.py" --all     # EVERY runner, one at a time
"$V" "$S/orchestrator/run_all.py"               # every section's run_section.py
"$V" "$S/07-09am_open/run_section.py"           # one section, full rebuild
"$V" "$S/07-09am_open/run_section.py" --check   # verify only, exit 2 on drift
```

`--all` runs runners **independently**: a failed section never hides the
others. Last verified: **10/10 ok**.

### Section flags (identical everywhere)

| Flag | Effect |
|---|---|
| *(none)* | full rebuild + reports + consistency check |
| `--date YYYY-MM-DD` | one session |
| `--reports-only` | re-render from existing evidence, no rescan |
| `--only <stage>` | one stage |
| `--check` | verify only, writes nothing, **exit 2 on drift** |

`09-10am_open` additionally accepts `--skip-check`.

### `--date` is a READ, not a rebuild — everywhere

This is the rule that keeps the denominators honest, and it applies to all
five sections. A one-date rebuild would replace a 17-session denominator with
`n=1` and make every published rate wrong.

Where a section's stages are inherently cross-session, `--date` routes to that
section's per-session tool and prints, leaving evidence byte-identical. Verified
on 07–09am: evidence checksums unchanged after `--date`.

---

## 4. Inside a section

```text
<section>/
├── run_section.py        ← THE ONE COMMAND (required, never optional)
├── README.md             ← what it is, how to run, what it does not say
├── <detectors>.py        ← section-owned measurement code
├── docs/
│   ├── INVENTORY.md          ← every identifier, window, threshold, run command
│   ├── FEATURE_MATRIX.md     ← what to borrow from shared/, what must not move
│   └── DATA_CONTRACT.md      ← storage authority (findings/ vs event_data/ vs reports/)
├── findings/             ← GENERATED evidence (JSON). Never hand-edited.
├── reports/              ← GENERATED reports (.md/.html). Never hand-edited.
└── tests/                ← section tests
```

### Hard boundaries

> **Doc names, decided 2026-10-26.** A section has ONE inventory document.
> `09-10am_open` merged its old `EVENT_INVENTORY.md` into `INVENTORY.md` (identifiers,
> windows, thresholds and the events it owns, in one file) and renamed
> `EVENT_DATA_CONTRACT.md` to `DATA_CONTRACT.md`. Sections that still carry a separate
> `EVENT_INVENTORY.md` (`11-12am_open`, `12-1pm_open`) keep it until they migrate; do
> **not** add a new `EVENT_INVENTORY.md` next to an existing `INVENTORY.md` in the same
> section — that split is how the two indexes drifted apart in the first place.

| Rule | Why |
|---|---|
| **Never hand-edit anything in `findings/` or `reports/`** | they are projections of the JSON. Change the scan, not the report. |
| **A section has exactly one `run_section.py`** | a live user must never have to learn two commands |
| **Every rate carries count + denominator** | a percentage without `n` is not evidence |
| **Population comes from `shared/population.py`** | never inline a date list |
| **Windows are half-open `[start, end)`** | an inclusive end double-counts the boundary bar |
| **Retire by superseding, never by deleting** | move to `.retired/<timestamp>/`, it stays recoverable |
| **A retired tool keeps its own doc** | historical docs move to `docs/retired_<date>/` with a banner |

---

## 5. `shared/` — import, never copy

16 clock-free measurement modules. None knows what time it is or which section
asked.

| Module | Measures |
|---|---|
| `anchors.py` | per-section start-of-hour anchor declarations |
| `consumption.py` | was the move taken back? |
| `coverage.py` | half-open UTC coverage helpers |
| `event_phase.py` | four-phase event decomposition, scale-free |
| `measurements.py` | small shared primitives; thresholds stay caller-owned |
| `population.py` | session population — ONE query, shared by every section |
| `query_market_features_30m.py` | read helpers for the derived `market_features_30m` table only |
| `returns.py` | return-to-origin and range containment |
| `smc_events.py` | SMC structures: legs, boxes, ladders, direction |
| `smc_structure.py` | thin boundary to `pyvsmc` |
| `spike_recurrence.py` | cross-day volume-spike recurrence |
| `start_of_hour.py` | start-of-hour measurement, one engine for every section |
| `structure.py` | window-agnostic structural detectors |
| `trend.py` | hourly market trend, clock-free |
| `volume.py` | regime-based volume measurements |
| `zigzag.py` | zigzag leg segmentation with wick suppression |

`shared/` also holds its own tests in `shared/tests/`.

---

## 6. `shared_features/` — the 30-minute feature product

It looks like a section and sits among them, which is exactly why it is called
out here.

**Status: UNFINISHED — under active development.** This folder's own
`README.md` is the authority, not this page. Anything below that describes
run commands or artifacts should be checked against it before use.

- **No `run_section.py`** — deliberately. It is a prototype.
- Its own README states it *claims no section, feeds no section, and is
  referenced by no section's report*, and that it must not be linked to one
  until a claim survives a null model. **That link rule is still binding.**
- It samples the **same clock axis at twice the density**: 30-minute
  blocks, **07:00–13:00 UTC (12 blocks/day)**, all six hourly anchors
  included.
- It reads **1-min raw bars** from `bars_1min`, not the pre-aggregated
  `market_features_30m`, because it needs per-block `path` and
  session-relative position, which the feature table does not carry.
- It is **not** a replacement for ~~`reports/report_start_of_hour_all_sections.md`~~.

### Two generations live in the folder — know which is which

| | iteration 1 (kept) | iteration 2 (**current**) |
|---|---|---|
| scanner | `scan_30min_map.py` | `scan_grade_scale.py` |
| authority | ~~`findings/30min_map.json`~~ | ~~`findings/grade_scale.json`~~ |
| report | `reports/30min_map.md` | `reports/grade_scale.md` | **— DELETED 2026-11-22 by the shared_features merge**
| axes | 1 (net, day-relative) | 3 — `DIR` / `ACT` / `POS` — plus raw `path` |
| calibration | per-DAY total | per-CLOCK-BLOCK, leave-one-day-out |
| sub-scores | none | 10-minute |

A **third artifact** re-slices iteration 2 without rescanning:

```bash
cd shared_features
python scan_grade_scale.py               # -> ~~findings/grade_scale.json~~
python scan_section_baseline.py          # -> findings/section_baseline.json
python render_grade_scale_report.py      # -> reports/grade_scale.md
python render_section_baseline_report.py # -> reports/section_baseline.md
python -m pytest tests/ -q               # 29 tests, run after ANY grading change
```

Iteration 1 is retained deliberately: its lag-1 reading (**47.9%**) against
iteration 2's (**51.3%**, 61/119) is the evidence that better measurement
did **not** manufacture an edge. **Do not delete `scan_30min_map.py` or its
outputs.**

### What is unfinished

- **The tempo hypothesis is still unsupported.** Lag-1 same-direction
  51.3% against a null p95 of 56.7%. This folder is a **ruler, not a
  signal.**
- **The 08:00 internal sign-flip rate (13/17, 76%) is descriptive only.**
  Adjacent sub-scores are not independent samples and a rotate-by-day null
  has not been run. Do not quote it as a finding.
- **Rungs are a published ladder, not calibration** — chosen so the scale
  spreads, not fitted to an outcome.
- **`POS` is the weak axis** — `+3` fired once in 204 block-days; `0`
  occupies 78/204 because most blocks finish near the session open.
- **Day-type variations** (quiet/active, trending/reversing) are **not built**.

---

## 7. `orchestrator/` — the only cross-section driver

| File | Role |
|---|---|
| `run_reports.py` | **the working driver.** `--all` runs every report runner independently. |
| `run_all.py` | calls each of the five `run_section.py` in turn |
| `run.py` | **RETIRED — hard stop.** Refuses to run; exit 2. Do not restore. |
| `__init__.py` | package marker |

> `orchestrator/run.py` used to map modules to hardcoded filenames, one of
> which was deleted 2026-09-30. It is now a refusal rather than a shim, because
> a file full of dead paths is how a section looks "working" while nothing
> checks whether the files it names exist.

### Two orchestrators, two jobs — the distinction that matters

| | `run_reports.py` | `run_all.py` |
|---|---|---|
| Calls | individual scanner/renderer scripts | each section's `run_section.py` |
| Use when | you want the reports rebuilt | you want evidence + reports + checks |
| Isolation | a failed runner never hides the others | same |

---

## 8. `tools/` and `tests/`

### `tools/` — the data layer, not research

Every entry carries a **state**: `ACTIVE` (run on demand), `SHIM` (delegates to
`shared/`), or `MIGRATION` (one-shot, already applied — rerunning is a no-op
unless new evidence lands).

| Script | Does | State |
|---|---|---|
| ~~`build_market_features.py`~~ | **DELETED 2026-11-22** — was a shim delegating to `shared/market_features.build_all`; superseded by `python -m shared_features.features` | RETIRED |
| `build_market_feature_baselines.py` | descriptive same-window baselines from `market_features_30m` — **the live baseline path** (`docs/GLOBAL_FEATURES.md`) | ACTIVE |
| `build_manifest.py` | read-only module manifest generator | ACTIVE |
| `volume_regime_diagnostics.py` | read-only regime volume diagnostics, 06:00–13:30; the only caller of `shared/query_market_features_30m.py` | ACTIVE |
| `section_meta.py` | measures every section's metadata → `<section>/section.meta.json`; `--check` exits 1 on drift | ACTIVE |
| `migrate_bars.py` | bars / sessions / window_catalog → `global_processed.duckdb` | MIGRATION (done) |
| `migrate_derived.py` | derived tier — trend / structure / spike_recurrence; `NO_ADAPTER` lists the deferred tables | MIGRATION (done) |
| `migrate_findings.py` | section evidence JSONs → `section_findings`; classifies grain first and **refuses** a whole-corpus file rather than inventing a date | MIGRATION (done) |

### `tests/`

Scripts-level tests covering `shared/` and `tools/`. Section tests live in the
section's own `tests/`.

```bash
"$V" -m pytest E:/1TradingApp/TradingTools/miniend/scripts -q
```

---

## 9. Adding something — the checklist

1. **Which question is it?** A question only one section asks → that section.
   Two sections → `shared/`.
2. **Register it in that section's `run_section.py`** as a STAGE (writes
   evidence) or a RENDERER (reads evidence). If it writes neither, it is not a
   stage.
3. **Does it write evidence?** → it goes in `findings/` and the check gains a
   freshness rule.
4. **Every rate carries `count` + `denominator`.**
5. **Update** the section's `docs/INVENTORY.md` (identifiers, windows, commands)
   and `docs/FEATURE_MATRIX.md` (shared vs section-owned) **in the same change**.
6. **Run** `run_section.py --check`. If it fails, the change is not done.
7. **Retiring something?** Move it to `.retired/<timestamp>/` — never delete.

---

## 10. The confusion this file exists to prevent

| Symptom | Reality |
|---|---|
| "Where does this detector go?" | §1 — question vs measurement |
| "This section has no scripts" | §3 — `11-12am` and `12-1pm` own theirs in `event_*` folders |
| "Is 30min_map a section?" | §6 — no, and it must stay unlinked |
| "Why is `orchestrator/run.py` broken?" | §7 — retired on purpose |
| "A report number looks wrong" | edit the scan, never `reports/` |
| "Can I rebuild for one date?" | §3 — `--date` is a read; a rebuild would destroy the denominator |
| "Should I delete this old tool?" | §4 — supersede into `.retired/`, never delete |

---

## Related

- `SECTION_TEMPLATE.md` — the per-section contract every section follows
- `RESULT_CONTRACT.md` — the `miniend.result/1.0` JSON envelope
- `INVENTORY.md` — every script, shared and section, with status
- `FEATURE_MATRIX.md` — capability matrix across sections
- `GLOBAL_FEATURES.md` — features that span sections
- `SCANNER_INDUCTION_GUIDE.md` — how to build a scanner correctly

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `findings/30min_map.json` | never existed in any commit |
| `findings/grade_scale.json` | never existed in any commit |
| `reports/report_start_of_hour_all_sections.md` | retired in `c77d549` (2026-11-19) |
