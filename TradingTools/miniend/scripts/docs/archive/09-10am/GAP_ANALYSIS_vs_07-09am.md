<!-- doc-ref-status: historical -->
> **Historical document.** File references here describe a layout that no longer exists and are
> kept as written. Do not update them to match the current tree; see
> `agents/bonsai/evidence/doc-ref-provenance.json` for when each cited file was removed.

# GAP ANALYSIS — 09–10am Open vs 07–09am Open

**STATUS: CLOSED 2026-11-07 — historical comparison of the 2026-11-05 tree.** Paths quoted below in the *old docs* column are evidence of what those docs claimed, not current paths. Current tree: `README.md` + `INVENTORY.md`.

**Mode:** read-only comparison. Evidence cite: `path` + heading, or `file:line` where the line was opened and read.
**Report under test:** `reports/09-10am.md` — 8 chapters at lines 10, 49, 150, 206, 225, 298, 313, 343 (verified).
**Baseline:** `07-09am_open/reports/` (8 artifacts) + `07-09am_open/tools/` (6 tools).
**Status convention:** `UNVERIFIED` = not opened / not readable as text. No number below is inferred.

---

## A. 07–09am artifacts → does 09–10am answer the same question?

| artifact | question it answers | does 09-10am answer it? (YES / PARTIAL / NO) | evidence (path + heading / file:line) | recommendation (PORT / SKIP + one-line why) | effort (S/M/L) |
|---|---|---|---|---|---|
| `07_00am_opening_index.md` | What shape does the round-hour opening take, one shape per session, plus everything else we already know about it? | PARTIAL | 09-10am has a shape ladder only for 09:00–09:10 (`reports/09-10am.md:49` "## 2. 09:00 Opening", `:51` "### 2a. 09:00–09:10 shape"); 07-09am classifies the whole opening window into 3 exhaustive states with per-session leg sequences (`07_00am_opening_index.md:13` "## 1. What the 07:00 opening does", `:40` "## 3. Per-session rows"). 09-10am publishes no per-session leg roster and no "known gaps in our own coverage" block (`07_00am_opening_index.md:149`). | PORT the per-session roster + known-gaps block only; the shape ladder already exists in 2a | L |
| `07-09am_spike_measurements.md` | When volume spike and structure break co-occur, and how much of the move survives (HELD / PARTIAL / FULL) | PARTIAL | 09-10am covers the volume half: `reports/09-10am.md:225` "## 5. Volume & Spikes" with 5a/5b/5c (`:227`, `:236`, `:270`). It does **not** publish consumption: the whole report has no consumption chapter (read end to end, 366 lines). 07-09am has it at `07-09am_spike_measurements.md:107` "## Consumption — how much of a move survives" (331 legs, HELD 11.8 / PARTIAL 31.4 / FULL 56.8%). Spike↔break co-occurrence lives at `:5` "## 1. Where both happen". | PORT consumption (highest-value single port); co-occurrence is a separate second-stage port (C7) | M |
| `07-09am_large_event_french_market_v4.md` | Per-session tool study: buildup → peak → sell, phase/conf decoder, the tag event measured inside its own perimeter, and what unresolved sessions did after the window | PARTIAL | 09-10am's analog is `reports/09-10am.md:99` "### 2d. London-open engine": it publishes averages (buildup length, surge volume ratio, sell-bar range/volume, `end_reason`) but no per-session rows (`07-09am_large_event_french_market_v4.md:93` "### A · Pre-peak", `:129` "### B · Post-peak"), no phase/conf decision-tree decoder (`:387` "How to read `phase` and `conf`"), and no post-window extension (`:277` "## H · Average time for unresolved movements", with the callout at `:34`). | PORT the post-window extension + per-session roster; SKIP the decoder — it reports how far the detector got, not a market fact, and 09-10am publishes `end_reason` instead | L |
| `report_start_of_hour.md` | Is the round-hour event real, does tolerance change the answer, does volume condition it, and what happens after it? | NO | 09-10am has no tolerance ladder and no pre-anchor padding measurement. Baseline: `report_start_of_hour.md:9` "## 1. The anchor-tolerance ladder — the load-bearing result", `:24` "## 2. Linking the coin flip to volume", `:43` "## 3. What happens after the event", `:52` "## 5. The pre-anchor padding (:45 → :00)". | PORT — the 09:00 anchor is already computed (see next row), so this is a rendering job | S |
| `report_start_of_hour.md` | Same engine across eight anchors — is 09:00 more reliable than 11:00? | NO (by design) | `report_start_of_hour.md:9` "## 1. Coverage" already publishes the 09:00 row: 8/17 first bar UP, p=1.000, HELD 4 / PARTIAL 10 / FULL 3; `:22` "## 2. Tolerance ladder, all eight anchors" gives 09:00 at 8/17 · 7/17 · 8/17. That file states at `report_start_of_hour.md:7` it is "**Owned by no section on purpose**". | SKIP as a 09-10am chapter; LINK to it instead — porting would make a cross-section result read as this section's own | S |
| `07-09am.html` | The section entry point: all chapters rendered as one readable HTML page | NO | `07-09am.html:4` `<title>07–09am pattern report</title>` with h1/h2 chapter styling (same file, `<style>` block). `09-10am_open/reports/09-10am.html` opens as a bare `<html>` + `PlotlyConfig` div (its first 4 lines) with **no** chapter markup — grep "Reading Rules" = 0 hits. The only `<title>` in the file belongs to the bundled plotly asset, not the page. | PORT the render step — the 8 chapters currently exist only as markdown | S |
| `section_overlay_2026-09-15_avgvol.html` | Single-session overlay: that day's price and volume against the cross-session mean, with spikes marked and the recurrence distribution beside it | PARTIAL | 09-10am has a chart stack but a different question: `chart/build_section_chart.py:1-4` builds three stacked panels (price + spike markers, volume + spike threshold, recurrence count) over x = 08:15–10:15 (`chart/build_section_chart.py:22-23`). The 07-09am overlay is the same three ideas in a plotly page whose axis titles are readable in the HTML source — `PRICE  NQ 1-min · 2026-09-15`, `VOLUME (bars) · cross-session MEAN`, `x  (per-session ratio)`, `% of sessions`, header `07-09am section overlay · 2026-09-15` — but it is a **single-session drill-down**, while 09-10am's chart is a cross-day summary. No per-session 09-10am chart exists. | PORT a per-session variant of the existing chart; chart infra already exists | M |
| `List of info for trading.md` | A hand-curated reading order: which sections matter and a one-line verdict on each | NO | `List of info for trading.md:69` "### Section index" maps numbered entries to report sections, and `:3`/`:39`/`:45` group them by artifact; each entry carries a verdict (e.g. `:49` "the load-bearing result", `:51` "Usless"). 09-10am has no equivalent curated digest — only `docs/INVENTORY.md` and `docs/FEATURE_MATRIX.md`, which classify events, not reading order. | SKIP — a fourth index would drift; `docs/LIST_OF_TOOLS.md` already proves that risk (see D) | S |

## B. 07–09am tools → already covered by 09–10am?

| tool | what it computes | already covered by 09-10am? | port or skip | why |
|---|---|---|---|---|
| `event_french_market_v4.py` | 1-min trend buildup → peak → progressive-low sell scan over 06:45–07:50, plus a 15-sec resistance tag in 07:16–07:19 gated on `body_pct ≤ 0.40`, `vol_ratio ≥ 1.30`, `wick_up ≥ 4.0t` (module docstring, "HYBRID: 1-min trend + 15-sec resistance tag") | PARTIAL | SKIP | `tools/event_london_opening.py` is the 09-10am analog (15sec, 08:45–09:15, sell scan to 09:35) and chapter 2d already publishes its buildup/sell measurements. The uncovered part is the wick-geometry tag, which has no 09-10am window. |
| `measure_0716_spike_event.py` | Measures the tag event strictly inside its own 3-minute perimeter: qualifying-bar gates, event length first→last hit, hits per session, wick ticks, range ticks, body %; publishes no aftermath (docstring, "WHY NOTHING OUTSIDE THE WINDOW") | NO | SKIP (pattern already honoured) | The window is literal 07:16–07:19 with no 09-10am equivalent, and the 09:19 bar is already classified per session in `reports/09-10am.md:206` "## 4. 09:19 Drop". The reusable rule — measure an event inside its perimeter, never with its aftermath — is already stated at `reports/09-10am.md:148`. |
| `measure_event_extension.py` | Extends the parent scan past its 07:50 stop to 08:30 and classifies what the peak actually did: `RESOLVED_DOWN` / `RESOLVED_UP` / `CHOPPED` / `NO_PEAK`, plus start/end/length of the movement (docstring "DIRECTIONAL HONESTY") | NO | PORT | 09-10am's nearest field is `end_reason` (`reports/09-10am.md:146`), which records that the scan stopped, not what price did. Baseline result: the parent resolves 8/17 inside its window while 11/17 resolve after 07:50 (`07-09am_large_event_french_market_v4.md:277` region). The 09-10am sell scan already runs to 09:35, so only the classification is missing. |
| `volume_filter_scanner.py` | General-purpose 1-min volume baseline and cross-session recurrence scanner with caller-supplied `--baseline` / `--target` windows (docstring, "intentionally independent of the calibrated event scripts") | YES | SKIP | Superseded by `pipelines/volume_context.py` (one stage: 30-min regime ratio, 1-min episodes, recurrence) feeding chapter 5 (`reports/09-10am.md:225`). Porting would create the second volume owner that V2 merged away. |
| `nt/nt_list_windows.py` | Enumerates visible NT8 top-level windows by title prefix (chart / depth chart / superdom / workspace / ninjascript), because the chart title does not contain "NinjaTrader" (docstring) | NO | SKIP for the report | Live-capture plumbing, not a measurement. `09-10am_open/tools/nt/` exists but is empty, so there is no 09-10am equivalent. |
| `nt/nt_live_read.py` | Deterministic anchor for a replayed chart: screenshot → read the price box → match against `bars_1min` → emit the exact bar timestamp as anchor JSON; the vision model reads a number, never a time (docstring) | NO | PORT (conditional) | Only worth it if 09-10am is ever coached live. It makes a replay claim auditable instead of a guess, but it contributes nothing to the 8 chapters. |

## C. SECTIONS TO ADD (recreatable for 09–10am)

| # | proposed section | extends chapter | data source it would read | why it is recreatable |
|---|---|---|---|---|
| C1 | 2e. Consumption — was the 09:00–09:45 wide move given back by 10:30? HELD / PARTIAL / FULL per session | Ch 2 (09:00 Opening), after 2d | `tools/consumption_0910.py` (exists, print-only) + `shared/consumption.py` thresholds + `bars_1min` to 10:30; evidence written to `event_data/` | The tool and thresholds already exist; only a renderer and chapter are missing. 07-09am grades 331 legs (HELD 11.8 / PARTIAL 31.4 / FULL 56.8%). |
| C2 | 2f. Post-window resolution — what the unresolved London-open sessions did after 09:35 | Ch 2, after 2d | extend `tools/event_london_opening.py`'s sell scan to 10:30 over `bars_1min`; classify `RESOLVED_DOWN` / `RESOLVED_UP` / `CHOPPED` / `NO_PEAK` + time-to-resolve | Field already exists in the tool's neighbourhood (`end_reason`, `reports/09-10am.md:146`); the classification is a small addition. |
| C3 | 5d. When the give-back starts — median clock time and lag from the leg extreme | Ch 5 (Volume & Spikes), after 5c | chapter 5b episode table joined to `bars_1min` after each peak | 07-09am publishes exactly this (median 08:06, 12-min lag, n=188) from the same bar table. |
| C4 | 1b. Anchor-tolerance ladder + first-bar UP/DOWN for the 09:00 and 10:00 anchors | Ch 1 (Scope & Coverage), after the module table | `findings/start_of_hour_all.json` via `shared/start_of_hour.py`, already rendered in `07-09am_open/reports/report_start_of_hour.md` §1–2 | Zero new measurement: the 09:00 row already exists (8/17, p=1.000 at ±0m; 7/17 at ±2m; 8/17 at ±4m). |
| C5 | 1c. Per-session roster — one row per session: 09:00–09:10 pattern, 09:15–10:00 pattern, leg count | Ch 1 (Scope & Coverage), or Ch 6 (Cross-event) | `event_data/normalized/<module>/<day>.json` (the report's declared source, `reports/09-10am.md:7`) | Same evidence the chapter tables are built from; 07-09am does it at `07_00am_opening_index.md:40`. |
| C6 | 7c. Wick-rejection geometry on a 15-sec tag window (body %, upper wick, volume vs trailing baseline) | Ch 7 (Parked / Low-confidence) | `bars_15sec` in the 09:0x tag window; gates copied from `measure_0716_spike_event.py` | The gate definitions are already written and tested; 09-10am has 15-sec coverage for 17/20 dates (`reports/09-10am.md:37`). |
| C7 | 3d. Spike ↔ structure-break co-occurrence — when volume and an SMC break land within 5 minutes | Ch 3 (Legs & Phase), after 3c | `bars_1min` SMC breaks joined to the chapter 5b spike episodes | 07-09am publishes the same join at n=308 (median 38.5 pts); 09-10am has both halves but never joins them. |

## D. VERDICT

**Is 09–10am relatively feature complete? NO.**

It is feature complete on *detection* — 5 detectors, 2 structure analyzers, 8 chapters, each with a denominator — and thin on *outcomes*. 07–09am's distinctive artifacts are all post-detection questions: did the move survive (consumption), did the unresolved session ever resolve (extension), and does the result survive a tolerance change (ladder). 09–10am answers "what happened"; 07–09am also answers "and then what".

Ranked highest-value gaps:

1. **Consumption chapter (C1) — effort S/M.** Capability without a chapter: `tools/consumption_0910.py` exists and is print-only, and `reports/09-10am.md` contains no consumption section (no occurrence of "consum" in the file). This is the single strongest port because 07–09am's consumption block is its only measure of survival, and because chapter 4 names a move (`09:19 Drop`) without ever asking whether it held.
2. **Post-window resolution (C2) — effort S.** 07–09am's own headline correction is that the scan's cutoff manufactured a finding: the tool resolves 8/17 inside its window while 11/17 resolve after 07:50 (`07-09am_large_event_french_market_v4.md:34`, "Read H first"). 09-10am already runs its sell scan to 09:35, so half the fix is in place; what is missing is naming the outcome and the time-to-resolve. Cheap, and it prevents the same "no_sell_bar means the market refused to move" misread that 07–09am had to retract.
3. **Rendered HTML entry point (A6) — effort S.** `07-09am.html` is the section's declared entry point ("This is NOT the section entry point — `reports/07-09am.html` is", `07_00am_opening_index.md:9`). `09-10am_open/reports/09-10am.html` is a plotly chart page (its only `<title>` is the bundled `plotly-logomark` asset, 0 hits for "Reading Rules"), so the 8 chapters are only readable as markdown. It is the cheapest gap and it makes every other review cheaper.

**Explicitly NOT worth the effort:**

- **Porting `report_start_of_hour.md`** — it is owned by no section on purpose (`report_start_of_hour.md:7`), and the 09:00 row is already published there. Duplicating it inside 09-10am would make a cross-section comparison read as this section's own result.
- **Porting `volume_filter_scanner.py`** — superseded by `pipelines/volume_context.py`; a second volume owner is the exact duplication V2 removed (`docs/V2_DESIGN.md:15` "## 1. Duplication map — where the repeats are").
- **Porting `List of info for trading.md`** — a curated reading order, not evidence. 09-10am already carries `INVENTORY` + `FEATURE_MATRIX` + `LIST_OF_TOOLS`; a fourth index is a maintenance liability, not coverage.
- **A literal port of `measure_0716_spike_event.py`** — its window (07:16–07:19) is literal and has no 09-10am analog; only the reusable rule is worth keeping.
- **Repairing BOX/FLAG** — already parked with a documented band-tracking defect and published as untrusted (`reports/09-10am.md:315`, `:323`). Not a missing feature; a locked decision.

**Doc drift to fix in the same pass (do not repeat these claims as fact):**

- `docs/LIST_OF_TOOLS.md:63-64` says "No `chart/` folder yet" — false, `chart/` exists (`build_0910_chart.py`, `build_section_chart.py`, `report_parser.py`).
- `docs/LIST_OF_TOOLS.md:64` says "No `tools/nt/` helpers yet" — the folder exists but **is empty** (verified by listing); the substance holds, the wording does not.
- The same doc's tables name files that are not in the tree: `event_leg_segmenter.py`, `event_directional_run_counter.py`, `utility_price_normalizer.py`, `pipelines/analyze_context_diagnostics.py`, `pipelines/build_spike_recurrence.py`, `renderers/compose_all_days_report.py`. Actual: `tools/legs.py`, `tools/phase_decompose.py`, `tools/consumption_0910.py`; `pipelines/{build_event_data,build_context_buffer,volume_context}.py`; `renderers/compose_report.py`.

---

*Read-only analysis. No pipeline was run; no report was regenerated.*




AI recommandations
----------------------------------------------

What it produced (verified, not trusted)
09-10am_open/docs/GAP_ANALYSIS_vs_07-09am.md — 74 lines, 8 artifact rows + 6 tool rows + 7 recreatable sections. Committed as 6c4e4c9.

I spot-checked its load-bearing claims myself:

claim	my check
"no consumption chapter"	grep -ci consum reports/09-10am.md → 0 ✅
"tools/consumption_0910.py exists, print-only"	8,040 B, 5 print() calls ✅
"09-10am.html is a chart page, not a report"	<title>plotly-logomark</title>, grep -c "Reading Rules" → 0 ✅
"LIST_OF_TOOLS says no chart/ folder"	confirmed false — fixed it ✅
"tools/nt/ exists but empty"	ls -A → empty ✅
Your three questions
1. Sections that can be recreated for 09-10am? — 7, ranked by value:

#	section	extends	why it's cheap
C1	2e. Consumption — was the 09:00–09:45 move given back by 10:30? HELD/PARTIAL/FULL	Ch 2	tool + thresholds already exist, only a renderer is missing
C2	2f. Post-window resolution — what unresolved London-open sessions did after 09:35	Ch 2	sell scan already runs to 09:35; only the classification is missing
C3	5d. When the give-back starts (median clock + lag from extreme)	Ch 5	same bar table 07-09am used
C4	1b. Anchor-tolerance ladder for 09:00/10:00	Ch 1	zero new measurement — 09:00 row already published (8/17, p=1.000)
C5	1c. Per-session roster (one row per session)	Ch 1/6	same normalized JSON the chapters read
C6	7c. Wick-rejection geometry on a 15-sec tag window	Ch 7	gates already written in measure_0716_spike_event.py
C7	3d. Spike ↔ structure-break co-occurrence	Ch 3	both halves exist, never joined
2. Tools still implementable? — 2 of 6, and only one matters.

PORT: measure_event_extension.py → classify RESOLVED_DOWN/UP/CHOPPED/NO_PEAK. This is the one with teeth: 07-09am's own headline correction was that its scan cutoff manufactured a finding (8/17 resolve inside the window, 11/17 after). 09-10am's end_reason records that the scan stopped, not what price did.
PORT (conditional): nt/nt_live_read.py — only if you ever coach 09-10am live.
SKIP: volume_filter_scanner.py (superseded by volume_context.py — porting recreates the duplication V2 just killed), event_french_market_v4.py (no 09-10am window), measure_0716_spike_event.py (literal 07:16–07:19 window), nt_list_windows.py (plumbing).
3. Feature complete? — NO, but honestly close. 5 detectors, 2 structure analyzers, 8 chapters, every number with a denominator. What's missing is the "and then what" layer.

The gap I'd fix first — and it's not a chapter
reports/09-10am.html is a plotly chart page, not a report. 07-09am's declared entry point is 07-09am.html (all chapters rendered); 09-10am's 8 chapters exist only as markdown. Effort S, and it makes every future review cheaper. Then C1 (consumption), then C2.

Two things worth flagging
Worker reliability: the supervisor's own note — "2 dispatch attempts returned nothing; 3rd wrote the file and hit its step cap mid-correction, so I applied 4 verified line fixes." Free-tier children failed twice before landing. It self-corrected, but that's the failure mode to expect.
Stray artifacts cleaned: the dex — "Write test file" child left dispatch_test.txt + tmp/ in the run dir. Removed. Run dir now holds only spec/plan/progress/review.md.


Lets to a checkpoint
-------------------------------------

Besfore we start implementing new features into this section

- does the implmentations will conflict with the currect report? or can we make the new implementations into a new report to review it before we consider merging them
- sesson 20261105_181447_c06fbb made a relatevly stable version:
    - can we make a list with all the changes and implementation. you can go beyong that sesson but those are the last good changes that should be implemented
    - do that same for this new proposed changes 
    - we make this list as a blueprint so we can implement it into the other sections like 10-11am and 11-12am 
    - having a blueprint will speed the reorganization and implemetation of missing tools and report  much faster

- lets make a plan for it the new recomandations and let opencode agents implement it if does not overlap with the already existing structure
- same for the .html file, make a new version so we can review both of them before we combine them

- let me if the plan can be implemented before start working on it 







