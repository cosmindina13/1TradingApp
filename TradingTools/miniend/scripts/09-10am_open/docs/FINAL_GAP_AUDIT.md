VERDICT: MINOR-GAPS

**STATUS: CLOSED 2026-11-07.** Historical audit of the 2026-11-05 tree. The companion outcomes report (now retired) was merged into `reports/09-10am.md` chapters 8–10; the report is now **11 chapters**, not 8; the 30-minute regime ratio and the normalized spike-recurrence artifact were retired; `event_data/context_diagnostics.json` now carries prior-day associations only. Every former outcomes-report reference below means `reports/09-10am.md` chapters 8–10.

# FINAL GAP AUDIT — 09-10am_open vs feature-complete

Read-only audit, 2026-11-05T21:2xZ. `run_section.py --check` = exit 0; 31 tests pass.
No stage, renderer or chart builder was run. Verdict rationale: **no measurement, chapter
or number is missing or wrong**. Two of the ten "feature complete" checks still fail —
check 7 (no literal owned twice) and check 8 (docs match disk) — plus a review page that no
command regenerates; and the parked BOX/FLAG defect is not a tuning problem but drift inside
a hand-copy of `shared/structure.py`. All four are hygiene/no-new-measurement except the
box/leg adoption, which re-measures chapter 7.

| item | claimed | verified | evidence (path:line) | significant? | effort |
|---|---|---|---|---|---|
| C1 consumption chapter | implemented | YES — 5 HELD / 5 PARTIAL / 5 FULL of 15 graded, 17 usable, ungraded named | `reports/09-10am.md (ch 8-10)`; key `summary.consumption.status_counts` in `findings/outcomes_0910.json` | no | — |
| C2 post-09:35 resolution | implemented | YES — 6 / 8 / 1 / 2 of 17, 14 timed, median 4 min | `reports/09-10am.md (ch 8-10)`; `summary.resolution` (+`n_timed`, `median_time_to_resolve_min`) | no | — |
| C3 give-back timing | implemented | YES — median clock 09:52, median lag 28 min, denominator stated as 15 of 17 | `reports/09-10am.md (ch 8-10)`; `summary.giveback` (`n_with_leg` 15) | no | — |
| C4 anchor ladder | link-only, no second copy | YES — chapter publishes no number at all; zero copies of the ladder figures in the outcomes layer | `reports/09-10am.md (ch 10)`; `render_parts/report_parts_v2/c10_roster.py:15,54-57`; target `07-09am_open/reports/report_start_of_hour_all_sections.md` exists | no | — |
| C5 per-session roster | implemented | PARTIAL — 17 rows exist, but columns are outcomes (consumption/wipe/resolution/give-back), NOT the GAP's "09:00-09:10 pattern / 09:15-10:00 pattern / leg count" | `reports/09-10am.md (ch 10)`; event patterns are aggregate-only in `reports/09-10am.md` ch 2–3 | no | M |
| C6 wick-rejection geometry | parked | CORRECTLY parked — no 09-10am tag window exists to measure; 15-sec data would allow one (17 sessions × 84 bars in 09:00-09:20) but the window is an undefined new event, not a borrow | GAP_ANALYSIS `C6`; `bars_15sec` count query; `reports/09-10am.md` ch 1 (17/20 15-sec coverage) | no | M |
| C7 spike ↔ structure-break join | parked, second stage | BOTH HALVES EXIST: 127 spike events (110 BOTH) with `start_utc`, and `structure_breaks()` shared and already joined by 07-09am at `NEAR = 5` min | `findings/spike_measurements_0910.json` (events=127, BOTH=110); `shared/smc_structure.py:65`; `07-09am_open/pipelines/scan_07_09am.py:47,175` | no | M |
| `measure_event_extension.py` (07-09am tool) | PORT | DONE — same question answered as C2 (RESOLVED_*/CHOPPED/NO_PEAK + time-to-resolve) | `reports/09-10am.md (ch 8-10)`; `pipelines/outcomes.py:190-255` | no | — |
| other 5 07-09am tools | 4 SKIP + 1 conditional | SKIPs hold on disk: no duplicate volume owner (`pipelines/volume_context.py` is the only one), `tools/nt/` still empty | `pipelines/volume_context.py:43-45`; `tools/nt/` | no | — |
| windows owned twice | "mirrors exactly" | CONFIRMED — 5 window pairs / 10 integer literals duplicated verbatim; plus `notable_pct 50.0` / `full_pct 100.0` restated although `shared/consumption.py` owns them | `tools/consumption_0910.py:47-53` vs `pipelines/outcomes.py:51-55`; `pipelines/outcomes.py:384-385` vs `shared/consumption.py:52` | yes | S |
| 09:35 boundary | single owner | mostly — `575` defined once in `pipelines/outcomes.py:57-58`; the london tool carries its own sell stop by design | `tools/event_london_opening.py:50` (`SELL_WINDOW_END = "09:35:00"`); `pipelines/outcomes.py:57-58` | no | — |
| shared re-implementation | imports the HOW | PARTIAL — 8 shared modules imported (population, measurements, coverage, event_phase, price_normalizer, consumption, spike_recurrence, volume), but two measurement bodies are hand-copied: `legs.detect_legs` is the same 40-line loop as `shared/structure.detect_legs`, and `find_boxes` is `shared/structure.detect_boxes` including all six calibrated constants (`-20 / 15.0 / 3 / 20 / 5 / 15`). The copy is where the parked BOX/FLAG defect lives: `:115-116` does a self-assigning "noop rollback" instead of recording where the band broke. Smaller copies: `coverage_block` (:125) vs `shared/coverage.coverage_from_counts`; `minute_of` (:95) vs `shared/consumption.minute_of` | `tools/legs.py:366` vs `shared/structure.py:104`; `tools/event_box_pattern_scanner.py:48-53,83,115-116` vs `shared/structure.py:54-65,259`; `pipelines/outcomes.py:95,125` | yes | M |
| doc drift — LIST_OF_TOOLS | "keep current" | FAILS — 11 references to 10 files deleted in `12dbc88` (`event_leg_segmenter`, `event_directional_run_counter`, `utility_price_normalizer` ×2, 3 `compose_*` renderers, `analyze_context_diagnostics`, `build_spike_recurrence`, `retired_2026-10-26/SECTION_HANDOFF.md`, `plan.md`); omits 5 modules that do exist (`phase_decompose`, `consumption_0910`, `pipelines/outcomes.py`, `compose_outcomes`, `build_context_buffer`); still says the 8 chapters are "markdown only" | `docs/LIST_OF_TOOLS.md:11,29,30,36,42,43,44,47,48,58,59,63-64` | no | S |
| doc drift — INVENTORY | checkpoint inventory | FAILS — 12 references to 4 retired filenames (`event_leg_segmenter`, `event_directional_run_counter`, `utility_price_normalizer`, `build_spike_recurrence`); "All seven event/measurement modules" while disk has 9 dirs; no mention of `outcomes`, `legs.py`, `phase_decompose.py` | `docs/INVENTORY.md:33,35,36,50-53,57,63,75,123,161-162` | no | S |
| doc drift — DATA_CONTRACT | canonical | PARTIAL — layout block lists 5 module dirs; disk has 9 (`event_length`, `london_open`, `outcomes`, `spike_recurrence` undocumented; no `findings/outcomes_0910.json`); two references to a nonexistent event_data/raw/ directory; says `reports/` mirror while only `09-10am.md` is mirrored | `docs/DATA_CONTRACT.md:13,26-37,39`; `event_data/reports/` holds one file | no | S |
| doc drift — SECTION_BLUEPRINT | port contract | STALE — 27 tests / 4 files (now 31 / 5), "1 renderer" (now 2), 2 stages (now 3), one `ALL_REPORTS` (now two) | `scripts/docs/SECTION_BLUEPRINT.md:31,40,129-133`; `run_section.py:63-65,69-83,96-103` | no | S |
| readable HTML entry point | REVIEW build exists | NOW REGISTERED — registered as renderer `report_html` in `run_section.py` and named in `LIST_OF_TOOLS`; no longer a standalone-only CLI | `reports/09-10am.html`; `chart/render_report_html.py`; `run_section.py` `RENDERERS["report_html"]` | no (resolved) | — |
| chart page preserved | chart page, not overwritten | YES — `reports/09-10am.html` still the plotly page (0 `<h2>`, title `plotly-logomark`); the review build uses a per-session panel | `reports/09-10am.html:1-4`; `chart/render_report_html.py:454` | no | — |

## Nothing significant left

Checked and adequate (all read on disk, not recalled):

- **Denominators.** Every rate in both reports carries count + denominator from the same
  17-session (or 16/15, stated) sample; rollover dates 07-31 / 08-05 / 08-11 are excluded
  and named as rollover, never as missing (`reports/09-10am.md` ch 1, 8–10).
- **Evidence regenerability.** `findings/outcomes_0910.json` carries population, windows,
  constants and per-session rows; the renderer only formats (`renderers/compose_report.py`
  through `render_parts/report_parts_v2/`).
- **Population ownership.** No inline date range anywhere; `shared.population.usable_sessions`
  is imported by every stage and tool (`grep` of `from shared` across `tools/ pipelines/ chart/`).
- **Freshness guard.** `--check` fails on a stale report, a missing population stamp or a
  population mismatch (`run_section.py:288-342`); observed exit 0 today.
- **Tests.** 31 pass in 5 files (6+10+3+4+8) — includes the CLI contract for the new keys.
- **Parked work stays visible.** BOX/FLAG and prior-session association remain chapter 7
  (`reports/09-10am.md:313-341`); the companion report does not delete or hide them.
- **Link-only boundary.** The anchor ladder is cited, not copied; no second ladder number
  exists in the outcomes layer (grep for `8/17`, `p=1.000`, `tolerance ladder`).
- **07-09am borrow surface is exhausted** except items deliberately skipped: consumption and
  post-window extension are answered; `volume_filter_scanner` is superseded; the reading-order
  digest and the 07:16-07:19 tag tool have no 09-10am analog by construction.

## Residual items, ranked

1. **S — one owner for the consumption windows.** `pipelines/outcomes.py` imports from
   `tools/consumption_0910.py` (or both import a single constants module) and delete the
   mirror; move `50.0 / 100.0` to `evidence["constants"]` read from `shared/consumption`.
   Closes feature-complete check 7.
2. **S — regenerate the four docs.** Rebuild `LIST_OF_TOOLS` from `tools/` +
   `pipelines/` + `renderers/` + `chart/`; add `outcomes` and the three missing module dirs to
   `DATA_CONTRACT`; correct `INVENTORY`'s "seven modules"; refresh `SECTION_BLUEPRINT`
   (31 tests / 5 files, 2 renderers, 3 stages, two `ALL_REPORTS`, `render_report_html.py`).
   Closes check 8.
3. **S — put the review HTML under the contract.** Either register `chart/render_report_html.py`
   as a documented post-report step and name it in `LIST_OF_TOOLS`, or promote it to
   `09-10am.html` and move the chart page to `09-10am_chart.html` (plan C-2, awaiting user).
4. **M — adopt the shared box/leg detectors instead of the copies.** `tools/legs.py:366`
   and `tools/event_box_pattern_scanner.py:83` are hand-copies of `shared/structure.py`;
   the published BOX/FLAG "band-tracking defect" is a no-op rollback inside the copy
   (`:115-116`). Importing `detect_boxes`/`detect_legs` deletes the drift, but it re-measures
   chapter 7, so it needs sign-off — the current park decision is "do not repair during
   output migration", which is why this is ranked below the S items.
5. **M — per-session event roster (C5 as specified).** One row per session with the
   09:00-09:10 pattern, the 09:15-10:00 pattern and the leg count. Data already exists in
   `event_data/normalized/{0900_0910,0915_1000,phase}/`; it is a table, not a measurement.
   Do it only if the section is meant to answer 07-09am's "one shape per session" question.
   **C7 stays parked** (both halves exist and 07-09am has the reference join at `NEAR = 5`;
   it is a new stage + chapter, M, worth it only when a section asks the joint question).
   **C6 stays parked**: no 09-10am tag window exists, so the work is defining a new event,
   not porting one.
