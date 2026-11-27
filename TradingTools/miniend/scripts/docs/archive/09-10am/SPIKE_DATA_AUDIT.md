# SPIKE / VOLUME EVIDENCE + TOOL AUDIT

**Scope:** read-only audit of spike/volume evidence artifacts and measurement tools across
`09-10am_open`, `07-09am_open` and `shared/`. **No file was modified to produce this
document.** All times are **UTC literal**. Python used: `E:/1TradingApp/.venv/Scripts/python.exe`.

Base dir for every path below: `TradingTools/miniend/scripts/`

## AMENDED 2026-11-07
Two artifacts audited here have since been retired. The normalized spike-recurrence JSON (event_data/normalized/spike_recurrence/0910.json) was **deleted**, and the `one_minute_spikes` block was **deleted**. `event_data/context_diagnostics.json` now holds exactly `schema, prior_day_associations, association_table, association_spearman, limitations` — no volume windows, no overlay, no spike payload. The LIVE trailing episodes now live in `findings/spike_measurements_0910.json` under `trailing_episodes` (57 episodes) and render as §3b of `reports/09-10am_spike_measurements.md`. Rows 2 and 3 below are marked accordingly; the rest is the record as of 2026-11-07. Q3 and Q4 still name `volume_context.one_minute_spikes` — read those as the pre-lift record: the lift landed as `shared.spike_recurrence.episodes(..., contiguous=True)` and the local copy is gone.

---

## Q1 — DATA: every spike/volume evidence artifact

| # | Artifact | Schema | Window covered | Baseline type | Window PARAM or HARDCODED |
|---|---|---|---|---|---|
| 1 | `09-10am_open/findings/spike_measurements_0910.json` | `population{sessions,n_sessions,dates,first,last,bars_1min,provenance}`, `config{window,floor,spike_x,near_min,leg_bars,tolerance,min_days,linkage,section_range_window,significance}`, `totals{events,spikes,breaks,BOTH,VOL_ONLY,PRICE_ONLY}`, `consumption{n_consumed_measured,consumed_mean_pct,consumed_median_pct,grades{FULL,HELD,PARTIAL},by_direction{UP,DOWN},timing{...}}`, `length{n,median_move_pts,mean_move_pts,max_move_pts}`, `clusters{BOTH[],VOL_ONLY[],PRICE_ONLY[]}` (each: `start,end,width_min,n_days,dates,n_events,mean_move_pts,max_move_pts,n_events_per_day,busiest_day,up_first,n_significant`), `generated_at_utc`, `why` | `09:00-10:00` (`config.window`); data loaded from 08:00 | **Same-minute cross-day leave-one-out** — `volume >= SPIKE_X(2.0) x mean of the SAME clock minute on OTHER days`, floor 0.20. **Not trailing.** | **HARDCODED** — `pipelines/spike_measurements.py:72` `LO, HI = dtime(9,0), dtime(10,0)`; echoed into output at `:414,:418`. Pre-roll `:212` `dtime(8,0)` also hardcoded. |
| 2 | `09-10am_open/event_data/context_diagnostics.json` | `schema="miniend.09_10_context/1"`, `prior_day_associations[]`, `association_table[]`, `association_spearman{}`, `limitations[]` — no volume/spike payload (retired 2026-11-07) | — | — | **CURRENT** — associations only |
| 3 | **RETIRED 2026-11-07** — the normalized spike-recurrence JSON (event_data/normalized/spike_recurrence/0910.json) was deleted; recurrence feeds nothing | — | — | — | — |
| 4 | `07-09am_open/findings/07-09am_scan.json` | `population{sessions,dates,first,last,bars_1min}`, `config{window,floor,spike_x,near_min,leg_bars,tolerance,min_days,linkage,significance}`, `totals{events,spikes,breaks,BOTH,VOL_ONLY,PRICE_ONLY}`, `consumption{...}`, `length{n,median_move_pts,mean_move_pts,max_move_pts}`, `clusters{BOTH[],VOL_ONLY[],PRICE_ONLY[]}` | `07:00-09:00` (`config.window`); data loaded from 06:00 | **Same-minute cross-day leave-one-out** — identical constants to artifact 1 | **HARDCODED** — `pipelines/scan_07_09am.py:52` `LO, HI = dtime(7,0), dtime(9,0)`; pre-roll `:172` `dtime(6,0)`; session filter `:161` `>= 115` bars. |
| 5 | `shared/spike_recurrence.py` — what it writes | **Writes nothing itself.** `build()` (`:179`) returns a dict; the caller persists it (`volume_context.py:301` → artifact 3). Public API: `SpikeConfig` (`:42-50`), `mark_spike_bars` (`:53`), `session_spikes` (`:79`), `find_recurring_windows` (`:136`), `build` (`:179`) | **none** — clock-free, takes caller-supplied `bars` | **Trailing** `baseline_minutes` (default 30) bars immediately before each bar (`:57`, `:100`) | **PARAMETER** — `SpikeConfig(baseline_minutes, spike_ratio, tolerance_minutes, min_sessions)`. No time literals anywhere in the module. |
| 6 | `shared/volume.py` — what it writes | **Writes nothing. Return-only** — no `json.dump`, no `open()`, no `write_text` in the file. API: `session_regime_metrics` (`:67`), `build_prior_session_baselines` (`:101`), `score_session_against_prior_baseline` (`:134`) | **none** — caller supplies `rows` and `session_date` | **Prior-session** regime averages (`minimum_sessions` parameter, `:105`) — not trailing, not intra-session | **MIXED** — `regimes` is a parameter with default `DEFAULT_REGIMES`; `DEFAULT_REGIMES`/`DEFAULT_WINDOWS_30M` are hardcoded constants at `:17-46` |

### VERDICT — is there ONE json holding all spike measurements?

**No. Each section rebuilds its own, and there are three *different* spike statistics in
play — not one statistic sliced three ways.**

1. **Cross-day leave-one-out spike** (`SPIKE_X=2.0`, same clock minute on other days).
   Computed twice, independently, in two ~410-line near-mirror pipelines:
   `spike_measurements.py` and `scan_07_09am.py`. Persisted to two different files
   (artifacts 1 and 4) with section-specific windows. Neither file is a superset of the
   other: they cover disjoint time ranges and disjoint `clusters` content.
2. **Trailing-30-minute 1-minute episode** (1.3x). **RETIRED from `volume_context.py` on
   2026-11-07.** The LIVE view is now built inside `pipelines/spike_measurements.py` via
   `shared.spike_recurrence.episodes(..., contiguous=True)` and published as
   `trailing_episodes` (57) in `findings/spike_measurements_0910.json`.
3. **Cross-day recurrence clusters** — **RETIRED 2026-11-07** with the `spike_recurrence`
   artifact; nothing reads it.

So: `09-10am` **cannot slice 09:00-10:00 out of a larger json** — `context_diagnostics.json`
is *already* sliced to 09:00-10:00 at write time (`volume_context.py:182-183`), and nothing
upstream of it is persisted. There is no all-sections, all-statistics spike file anywhere in
the repo. The window is baked in at *computation* time, not at *read* time, so a shared
artifact cannot be produced without first parameterising the computation.

---

## Q2 — GENERALISATION: can one builder serve both sections?

### Call graph

They do **not** share a builder. `diff -u` between the two pipelines reports **122 changed
lines out of ~410**; every difference is a window literal, a docstring, or a
population-loading variant. Each file defines its own `_leg_stats`, `load`, `scan`,
`_consumption_stats`, `cluster`, `main`.

- **09-10am** — `spike_measurements.py:394 main()` → `load()` (`:175`) → `scan()` (`:200`)
  → `_leg_stats()` (`:81`) → `cons.measure_wipe` (`:153`) / `cons.grade_wipe` (`:154`);
  breaks from `sms.structure_breaks` (`:215`); significance constants from
  `shared/smc_events.py:48,51`.
- **07-09am** — `scan_07_09am.py:354 main()` → `load()` (`:150`) → `scan()` (`:164`)
  → `_leg_stats()` (`:61`) → same shared consumption/structure calls (`:128`, `:175`).

Six constants are byte-identical in both files:

| constant | value | 09-10am | 07-09am | meaning |
|---|---|---|---|---|
| `FLOOR` | 0.20 | `:65` | `:45` | ignore minutes whose own-time-of-day mean is tiny |
| `SPIKE_X` | 2.0 | `:66` | `:46` | volume vs SAME minute on other days, leave-one-out |
| `NEAR` | 5 | `:67` | `:47` | minutes within which spike & break are "the same event" |
| `LEG_BARS` | 10 | `:68` | `:48` | bars over which a leg is measured |
| `TOL` | 5 | `:69` | `:49` | clustering tolerance in minutes |
| `MIN_DAYS` | 2 | `:70` | `:50` | < 2 distinct days is a unique event, not reported |

### Verdict: YES — one builder can serve both, but only if two things stay parameters

Five differences exist. **Two of them move published numbers.**

1. **Section-range definition — MOVES NUMBERS.** `09-10am` restricts the significance
   denominator to `LO..HI` (`spike_measurements.py:104`:
   `sec = [x for x in sel if LO <= x[0].time() < HI]`). `07-09am` uses the whole `sel`
   including pre-roll (`scan_07_09am.py:83`: `whole_hi = max(x[2] for x in sel)`).
   Re-running `07-09am` with the `09-10am` rule gave `sig` 348→350, `BOTH` 308→310,
   `PRICE_ONLY` 5→3 (2 events change class).
2. **Pre-roll start — MOVES NUMBERS.** `09-10am` `dtime(8,0)` (`:212`); `07-09am`
   `dtime(6,0)` (`:172`). Forcing pre-roll to 0 on `09-10am` gives 112 events vs 127
   published (`BOTH` 110→92).
3. **Session filter — same population, verified equal.** `07-09am` keeps sessions with
   ≥115 bars in window (`:161`); `09-10am` uses `shared.population.usable_sessions`
   (`:184`). Both published files carry the identical 17 dates and `bars_1min: 18261`.
4. **Population return shape — differs, no number moves.** `07-09am load()` returns a dict;
   `09-10am load()` returns `(sessions, prov, days)`.
5. **Cosmetic only.** `length.median_move_pts` rounding (`:434` vs `:390`);
   `generated_at_utc`/`why` present only in `09-10am` (`:441-445`); `config.section_range_window`
   only in `09-10am` (`:418`). `clusters` keys are identical field-by-field.

### Every hardcoded window found

| file:line | literal | what it bounds | class | status |
|---|---|---|---|---|
| `09-10am_open/pipelines/spike_measurements.py:72` | `dtime(9,0), dtime(10,0)` | spike window + significance denominator | spike | HARDCODED |
| `09-10am_open/pipelines/spike_measurements.py:212` | `dtime(8,0)` | structure-break pre-roll | load | HARDCODED |
| `09-10am_open/pipelines/spike_measurements.py:414,418` | `"09:00-10:00"` | output label + config echo | display | HARDCODED |
| `07-09am_open/pipelines/scan_07_09am.py:52` | `dtime(7,0), dtime(9,0)` | spike window + significance denominator | spike | HARDCODED |
| `07-09am_open/pipelines/scan_07_09am.py:161` | `>= 115` | session bar-count filter | load | HARDCODED |
| `07-09am_open/pipelines/scan_07_09am.py:172` | `dtime(6,0)` | structure-break pre-roll | load | HARDCODED |
| `07-09am_open/pipelines/scan_07_09am.py:371` | `"07:00-09:00"` | output label | display | HARDCODED |
| `09-10am_open/pipelines/volume_context.py:55` | `WINDOWS` = 09:00/09:30/10:00 | 30-min regime rows | spike | HARDCODED |
| `09-10am_open/pipelines/volume_context.py:59` | `WINDOW_UTC = "09:00-10:00"` | recurrence window label | display | HARDCODED |
| `09-10am_open/pipelines/volume_context.py:182-183` | `TIME '09:00:00' … '10:00:00'` | 1-min episode slice | spike | HARDCODED |
| `09-10am_open/pipelines/volume_context.py:213-214` | `TIME '09:00:00' … '10:00:00'` | 15-sec overlay slice | load | HARDCODED |
| `09-10am_open/pipelines/volume_context.py:188` | `i-30` | trailing baseline length | spike | HARDCODED (vs `SpikeConfig.baseline_minutes`) |
| `09-10am_open/tools/legs.py:67` | `"09:00:00"/"10:00:00"` | leg scan window | spike | HARDCODED |
| `09-10am_open/tools/legs.py:77` | `SCAN_LO, SCAN_HI = 525, 600` | scan 08:45–10:00 | spike | HARDCODED |
| `09-10am_open/tools/legs.py:78-79` | `EARLY 540,564` / `LATE 565,599` | early/late split | display | HARDCODED |
| `09-10am_open/tools/legs.py:319` | `lo="08:45:00", hi="10:00:00"` | bar fetch | load | HARDCODED default |
| `07-09am_open/tools/measure_event_extension.py:60-64` | `WIN_START 06:45`, `TOOL_END 07:50`, `EXTEND_TO 08:30`, `HOLD_MIN 3`, `LATE_MIN 10` | extension study window | spike | HARDCODED |
| `07-09am_open/tools/measure_0716_spike_event.py:52-53` | `"07:16:00"/"07:19:00"` | spike tag window | spike | HARDCODED |
| `shared/consumption.py:375-376` | `scan_lo=630 … res_hi=765` | E7 defaults (11:00 clock) | spike | HARDCODED **defaults**, unused by both pipelines |
| `shared/event_phase.py:52-57` | `640/660/661/687/655` | 11:00 phase windows | display | HARDCODED — **KNOWN offender**; parameterise via `PhaseWindows` before any reuse |

**Clock-free, verified:** `shared/consumption.py` — `minute_of()` (`:57`) and `window()`
(`:61`) take caller-supplied `lo, hi`; the `detect_event7` literals are keyword defaults
that neither pipeline invokes. `shared/smc_events.py` (`:25`) and
`shared/smc_structure.py` (`:14`) are also clock-free.

### Proposed shared signature

```python
def build_spike_events(
    sessions: dict[str, list[tuple]],
    *,
    lo: time,
    hi: time,
    pre_roll: time,
    section_range: tuple[time, time] | None = None,
) -> list[dict]:
```

Call sites that reproduce today's published numbers exactly:

```python
# 09-10am_open/pipelines/spike_measurements.py
build_spike_events(sessions, lo=time(9, 0), hi=time(10, 0),
                   pre_roll=time(8, 0), section_range=(time(9, 0), time(10, 0)))

# 07-09am_open/pipelines/scan_07_09am.py
build_spike_events(sessions, lo=time(7, 0), hi=time(9, 0),
                   pre_roll=time(6, 0), section_range=None)  # None = whole `sel`
```

`section_range=None` means "use the whole selection including pre-roll", which is
`07-09am`'s current behaviour. Any unification that picks ONE section-range rule or ONE
pre-roll for both sections **will change a published number** in at least one section.
This signature is the only shape that serves both without moving a number.

---

## Q3 — THE 5b QUESTION: what already measures episode duration?

**5b target:** trailing-baseline 1-minute volume episodes — contiguous bars at ≥ 1.3x the
mean of the **preceding 30 minutes**, reported with `start, end, duration, peak_volume,
mean_volume, baseline`.

### Headline finding: 5b already exists — twice, and neither is generalised

| tool | what it measures | resolution | can it do 5b? | window PARAM/HARDCODED | what would change |
|---|---|---|---|---|---|
| **`09-10am_open/pipelines/volume_context.py:176 one_minute_spikes()`** | **Exactly 5b.** Docstring: *"Find contiguous 1-minute volume episodes above 1.3x the preceding 30-minute mean."* Emits `session_date, start_utc, end_utc, duration_minutes, baseline_average_volume, peak_volume, mean_episode_volume` | 1-min | **YES — already is 5b** | **HARDCODED** — SQL slice `:182-183`, baseline length `:188`, ratio `:54` | Hoist to `shared/`; take `(start, end, baseline_minutes, spike_ratio)`; delete the local copy |
| **`shared/spike_recurrence.py:79 session_spikes()`** | Second 5b-shaped implementation. Trailing `baseline_minutes` (default 30) × `spike_ratio` (default 1.3); groups marked bars within a **5-minute merge tolerance**, not strict contiguity. Emits `start_utc, peak_utc, end_utc, start_minute, peak_minute, duration_bars, peak_volume, peak_ratio` | 1-min | **ADJUST** — right baseline, wrong grouping, missing `mean_episode_volume` / `baseline_average_volume` | **PARAMETER** — `SpikeConfig` (`:42-50`); clock-free, caller supplies bars | Add `baseline_average_volume` + `mean_episode_volume` (additive keys), and a `contiguous=True` mode that drops the 5-min tolerance |
| `shared/consumption.py` | PRICE give-back: E7 wide event, wipe vs the event's own size, 50%/100% grades | 1-min | **NO** | **PARAM** — `minute_of` `:57`, `window` `:61` take `lo,hi`; `detect_event7` defaults `:375-376` unused by both pipelines | Predicate is points-travelled, not volume ratio. Structural analogue only: `count_secondary_attempts` (`:233`) does "find a contiguous qualifying run, measure its extent" |
| `shared/measurements.py` | `segment_metrics()` only: `bar_count, net_points, range_points, path_points, efficiency` over price columns | 1-min | **NO** | **none** — 19 lines, no window | Useful only as the record-field helper once a run is found |
| `shared/volume.py` | volume per 30-min regime + prior-session baseline comparison | 30-min regime buckets | **ADJUST** | regimes PARAM (`:70`), `DEFAULT_REGIMES`/`DEFAULT_WINDOWS_30M` HARDCODED `:17-46` | Compares PRIOR SESSIONS, not a trailing intra-session window; never emits start/end/peak of a contiguous run — no grouping |
| `09-10am_open/tools/legs.py` | two PRICE segmenters: `detect_events()` (`:107`, baseline = 09:00 close, thresholds caller-supplied `:62-66`) and `detect_legs()` (`:359`, adapter over `shared.structure`) | 1-min | **ADJUST** (right shape, wrong predicate) | **HARDCODED** — `:67` window, `:77` `SCAN_LO/HI=525,600`, `:78-79` EARLY/LATE, `:319` fetch defaults | Has contiguous same-label run → extent. Swap ticks-from-baseline for volume-ratio |
| `07-09am_open/tools/measure_event_extension.py` | PRICE post-peak resolution states (extend / hold / late) from an externally supplied peak | 1-min | **NO** | **HARDCODED** — `:60-64` | One move per session; no volume, no run-finding |
| `07-09am_open/tools/measure_0716_spike_event.py` | volume-ratio gate `VOL_RATIO_MIN = 1.30` (`:55`) in `qualifies()` (`:78-90`), plus body_pct and wick gates | **15-second** (`:59-66`) | **ADJUST** | **HARDCODED** — `WIN_START "07:16:00"`, `WIN_END "07:19:00"` (`:52-53`) | Baseline is a **frozen snapshot** `rows[date].get("resistance_base_vol")` (`:103`), not computed from trailing bars; counts hits and first→last hit span, not contiguous runs |
| `07-09am_open/tools/volume_filter_scanner.py` | per-minute spikes + cross-session recurring *areas*; `local_ratio = volume / mean(preceding N minutes)` (`:192-196`), `build_areas` (`:275`) | 1-min | **ADJUST** | **PARAM** — `--baseline` `:524`, `--target` `:525`, `--trailing-minutes` `:526`, `--local-threshold 1.3` `:527` | Already has the 5b baseline and the CLI parameters. Missing only the grouping step: reports per-minute rows and cross-session areas, never one contiguous-episode record |
| `07-09am_open/pipelines/scan_07_09am.py` | pipeline: cross-day leave-one-out spike (`:193-198`) + price legs `_leg_stats` (`:61`) + consumption | 1-min | **NO** | **HARDCODED** — `:52`, `:48` | Spike predicate is same-minute leave-one-out across days, not trailing — a different statistic |

### 5b gap analysis

The statistic exists; the **generalisation** does not. `volume_context.one_minute_spikes`
produces the exact 5b record, but:

- its SQL slice is hardcoded to `09:00:00–10:00:00` (`:182-183`);
- its baseline length is a literal `30` (`:188`) while `shared/spike_recurrence.SpikeConfig`
  already carries `baseline_minutes=30` as a parameter;
- the 1.3 boundary is a section constant (`:54`), not a `SpikeConfig` field;
- it lives in a section pipeline, so `07-09am` cannot use it.

The correct target is therefore **not** to write 5b from scratch and **not** to start from
`volume_filter_scanner.py`. It is to lift `one_minute_spikes` into
`shared/spike_recurrence.py` next to `SpikeConfig`, and delete the local copy.

Caveat on comparability: the published spike counts in both sections
(`BOTH/VOL_ONLY/PRICE_ONLY`) use a **same-minute leave-one-out** baseline (`SPIKE_X=2.0`),
so 5b is a **different statistic** — it cannot be cross-checked against those counts, and
replacing them with 5b would change every published spike number.

### `volume_filter_scanner.py` exit 2 — salvageable

**Verdict: SALVAGEABLE — missing required argument, not structural.**

- `main()` (`:583-591`) catches only `duckdb.Error, OSError, ValueError` → returns 1.
  Anything else propagates as a traceback = exit 1, never 2.
- The only `SystemExit(2)` path is **argparse's own error handler**: `parser.error()`
  at `:554` inside `parse_args`, plus argparse usage errors. Both print usage to stderr
  and exit 2.
- `:549-550` — `if not args.all_dates and not args.dates and args.start_date is None:
  raise ValueError("provide --start-date, --dates, or --all-dates")` → caught at `:553` →
  `parser.error(...)` → **exit 2**.
- The renderer invokes it with no date selector: `render_parts/report_parts_main/common.py:216`
  runs `[sys.executable, str(SECTION_DIR / "volume_filter_scanner.py"), ...]`; the artifact
  text is literally `_volume_filter_scanner failed (exit 2) - not a finding_` in
  `reports/07-09am.html:141` and `reports/07-09am_spike_measurements.md:71`.

**Fix:** pass a date selector (`--all-dates`, or `--dates …`). **No code change required.**
The docstring's own example (`:9`) shows the intended shape.

Stale note: `findings/07-09am_volume_scanner.json:2` claims the tool "was deleted"
2026-09-30 and "can no longer be re-run" — but `tools/volume_filter_scanner.py` exists
(595 lines). That snapshot note is stale and should not be trusted.

---

## Q4 — RECOMMENDATION

| # | Item | Verdict | Exact file | Exact signature to add / change | Section files then deleted | Alters a published number? |
|---|---|---|---|---|---|---|
| 1 | `09-10am_open/pipelines/volume_context.py` → `one_minute_spikes` | **GLOBALISE** | `shared/spike_recurrence.py` | `def episodes(bars: Bar, cfg: SpikeConfig, *, contiguous: bool = True) -> list[dict[str, Any]]` — emits `start_utc, end_utc, duration_minutes, baseline_average_volume, peak_volume, mean_episode_volume` | delete the local body `volume_context.py:176-207`; call `episodes(rows, SpikeConfig(baseline_minutes=30, spike_ratio=SPIKE_RATIO))` | **NO** if the SQL slice and `30`/`1.3` are passed through unchanged. **YES** if `contiguous` is set False or the ratio changes |
| 2 | `shared/spike_recurrence.py` → `session_spikes` | **ADJUST (additive)** | `shared/spike_recurrence.py` | `def session_spikes(bars: Bar, cfg: SpikeConfig, *, contiguous: bool = False) -> list[dict[str, Any]]` — add `baseline_average_volume` and `mean_episode_volume` keys | none | **NO** — additive keys only; `spike_recurrence/0910.json` keeps `spikes_total=65` and its 9 windows |
| 3 | `09-10am_open/pipelines/spike_measurements.py` | **GLOBALISE** | new `shared/spike_builder.py` | `def build_spike_events(sessions: dict[str, list[tuple]], *, lo: time, hi: time, pre_roll: time, section_range: tuple[time, time] \| None = None) -> list[dict]` (Q2) | the duplicated `_leg_stats`/`scan`/`_consumption_stats`/`cluster` (~330 lines); file reduces to `load()` + `main()` | **NO** at `lo=9:00, hi=10:00, pre_roll=8:00, section_range=(9:00,10:00)` — reproduces `127/110/15/2` |
| 4 | `07-09am_open/pipelines/scan_07_09am.py` | **GLOBALISE** | new `shared/spike_builder.py` | same `build_spike_events` | the duplicated `_leg_stats`/`scan`/`_consumption_stats`/`cluster` (~330 lines) | **NO** at `lo=7:00, hi=9:00, pre_roll=6:00, section_range=None` — reproduces `355/308/42/5` |
| 5 | `09-10am_open/pipelines/volume_context.py` → `WINDOWS` / `WINDOW_UTC` | **ADJUST** | `09-10am_open/pipelines/volume_context.py` | `def run(repository: Path = REPOSITORY, db_path: Path = DB_PATH, *, window: tuple[time, time] = (time(9,0), time(10,0))) -> dict` | none | **NO** with the default; **YES** for any other window (the 30-min regime rows are keyed `09:00:00`/`09:30:00`) |
| 6 | `shared/consumption.py` | **REUSE AS-IS** | — | no change — clock-free, already shared by both pipelines | none | **NO** |
| 7 | `shared/measurements.py` | **REUSE AS-IS** | — | no change — `segment_metrics` is the record-field helper | none | **NO** |
| 8 | `shared/volume.py` | **REUSE AS-IS** | — | no change — return-only, writes no evidence artifact; prior-session baseline is a different question from 5b | none | **NO** |
| 9 | `09-10am_open/tools/legs.py` | **ADJUST (only if reused)** | `09-10am_open/tools/legs.py` | `def detect_events(bars, baseline, *, threshold_ticks=15, settle_ticks=10, min_bars=3, window: tuple[time, time] = (time(9,0), time(10,0)))` | none | **NO** with defaults. Not needed for 5b — it is a price tool |
| 10 | `07-09am_open/tools/measure_event_extension.py` | **REUSE AS-IS** | — | no change — price, different question | none | **NO** |
| 11 | `07-09am_open/tools/measure_0716_spike_event.py` | **ADJUST** | `07-09am_open/tools/measure_0716_spike_event.py` | `def measure(*, window: tuple[str, str] = (WIN_START, WIN_END), base_vol: float \| None = None) -> dict` — allow a computed trailing baseline instead of the frozen `resistance_base_vol` snapshot | none | **YES** — recomputing the baseline instead of using the snapshot changes `0716_spike_event.json` hit counts |
| 12 | `07-09am_open/tools/volume_filter_scanner.py` | **ADJUST — fix the caller, not the tool** | `07-09am_open/render_parts/report_parts_main/common.py:216` | pass `--all-dates` in the argv list; the tool itself needs no change | none | **NO** — it currently contributes no number (the report prints the exit-2 failure line) |
| 13 | `shared/event_phase.py` | **ADJUST before any reuse** | `shared/event_phase.py` | parameterise `PhaseWindows(flow_lo, flow_hi, event_min, post_lo, post_hi, priming_lo)` (`:52-57`) — do **not** reuse it unparameterised | none | **NO** for `09-10am`/`07-09am` (neither imports it); **YES** for any 11:00 section |

### Net recommendation

1. **Do 5b first, and do it as a lift, not a build.** `volume_context.one_minute_spikes`
   already is 5b; move it into `shared/spike_recurrence.py` as `episodes(...)`, delete the
   local copy, and let `07-09am` call the same function with its own window. This is the
   only change in this audit that delivers a new capability for both sections at ~zero
   numeric risk.
2. **Do the `build_spike_events` merge second**, and only with both `section_range` and
   `pre_roll` as parameters — otherwise you break `07-09am`'s `BOTH=308` or `09-10am`'s
   `events=127`.
3. **Do not touch the LOO statistic.** 5b is a different measurement; swapping the
   published spike counts onto it would invalidate every number in both sections' reports.
4. **`volume_filter_scanner.py` is not broken** — one missing CLI argument in the renderer.
   Fix the caller; keep the tool.

---

## Evidence

Read-only commands run (all against `TradingTools/miniend/scripts/`):

- `E:/1TradingApp/.venv/Scripts/python.exe -c "import json; walk(json.load(open(...)))"` on
  `spike_measurements_0910.json`, `context_diagnostics.json`, `07-09am_scan.json` — top-level
  keys and nested field names quoted verbatim in the Q1 table.
- `grep -n "FLOOR|SPIKE_X|NEAR|LEG_BARS|TOL|MIN_DAYS|dtime("` on both pipelines — constants
  table and window lines.
- `sed -n '100,108p' spike_measurements.py` and `sed -n '78,88p' scan_07_09am.py` — the
  section-range divergence (`sec = [x for x in sel if LO <= ...]` vs `whole_hi = max(...)`
  over the whole `sel`).
- `sed -n '176,210p' volume_context.py` — `one_minute_spikes` body, the 09:00–10:00 SQL
  slice, `volumes[max(0, i - 30):i]`, and the six emitted fields.
- `sed -n '30,115p' shared/spike_recurrence.py` — `SpikeConfig`, `mark_spike_bars`,
  `session_spikes` (5-minute merge tolerance at `:91`), `_representative`.
- `grep -n "json|write|open(" shared/volume.py` → **no matches** (return-only, writes nothing).
- `sed -n '520,560p' 07-09am_open/tools/volume_filter_scanner.py` — argparse block and the
  `parser.error` exit-2 path at `:549-554`.
- `sed -n '50,60p;75,95p;100,106p' 07-09am_open/tools/measure_0716_spike_event.py` —
  `WIN_START/WIN_END`, `VOL_RATIO_MIN = 1.30`, `qualifies()`, the `resistance_base_vol` snapshot.
- `sed -n '60,82p' 09-10am_open/tools/legs.py` — `WINDOW_START/END`, `SCAN_LO/HI`, EARLY/LATE.
- `grep -rn "context_diagnostics"` — its writer is `09-10am_open/pipelines/volume_context.py`
  (`:220-223`).
