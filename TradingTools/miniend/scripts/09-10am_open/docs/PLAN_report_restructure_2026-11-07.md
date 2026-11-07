# 09–10am report restructure — plan (from "Stuff that i see 2.md")

Status: **FINISHED 2026-11-07** — every phase implemented (P1–P6 plus the P2 merge); kept as the record. As-built: ONE report, 11 chapters; `09-10am_outcomes.*` retired; the spike-measurements report is separate.

## Signed-off amendments (2026-11-07)

1. **§2 stays as-is.** 2c is not folded into 2d. Two peak-minute tables over the same 15s bars is accepted duplication for now.
2. **3b is demoted** to a three-line summary under 3c (in flight). No thresholds or windows touched.
3. **3a is NOT re-windowed.** 09:15–10:00 stays; the section does not widen its range unless the event demands it later. Denominator/wording fix still applies.
4. **§5 is not edited in place.** Instead a NEW isolated artifact `reports/09-10am_spike_measurements.md` is built to the 07–09am structure (`07-09am_spike_measurements.md`: cross-day same-minute 2.0x baseline, spike↔break within 5 min, consumption H/P/F, give-back timing, complete-linkage tiling) so the two sections share one measurement vocabulary. It is evaluated on its own before anything is promoted into the main report.
5. **Uniform structure rule:** sections measure the same section with the same global tools, then print only what they need — not small private detectors per chapter.
6. **§5 decisions (2026-11-07):** 5a REMOVE (mean ratio 1.0/1.0 — no discrimination). 5c REMOVE (superseded by the cross-day census; its trailing baseline reads 17/17 at 09:00–09:06 where the honest read is 12/17). 5b MOVES into `09-10am_spike_measurements.md` as a "trailing-baseline episodes — LIVE view" section, rebuilt on the shared implementation with an 08:00 warm-up (24–27 as shipped → **43** episodes; the shipped number is a starved denominator). Main report §5 becomes a three-line pointer. 3d stays for now.
7. **Recurrence half of `pipelines/volume_context.py` RETIRED** (approved) — with 5c gone, `spike_recurrence/0910.json` feeds nothing; its `check_consistency` population block goes with it.
8. **Mirror the spike-measurements generator into 07–09am** (approved) so both sections publish the identical structure.
9. **Open question before implementing 5b:** is there one global spike JSON a section can slice by window, and does an existing tool already measure episode duration? Audit dispatched → `docs/SPIKE_DATA_AUDIT.md`.
Baseline: `run_section.py` full run = EXIT 0, 64 tests green, 17 usable sessions, n=17 denominators.
Every phase ends with: `python run_section.py` (EXIT 0) + `pytest` green + the report diff shown before the next phase starts.

## 0. What the current artifacts actually are

| Artifact | Written by | Role |
|---|---|---|
| `reports/09-10am.md` | `renderers/compose_report.py` → `render_parts/report_parts_v2/c1..c11` | main report, **11 chapters** (c1..c11) |
| the former outcomes report (09-10am_outcomes.md) | the former compose_outcomes.py | **RETIRED 2026-11-07** — merged into the main report's chapters 8–10 |
| `reports/09-10am.html` | `chart/render_report_html.py` (`RENDERERS["report_html"]`, last) | entry page = ch1–8 + 5 outcomes + chart |
| the former outcomes HTML (09-10am_outcomes.html) | **nothing** — hand-frozen 2026-11-05 21:19 snapshot with `BANNER = "REVIEW BUILD"` | **DELETED 2026-11-07** — was the hand-frozen review build |
| `reports/09-10am_spike_measurements.md` | `renderers/render_spike_measurements.py` | separate spike-measurements report (not in `run_section.py`) |

Historical note: P6 (one spike detector) was superseded by the 2026-11-07 split — the trailing LIVE view now lives in the spike-measurements report (§3b) and chapter 5 of the main report is a pointer.

**The two HTMLs are the same document.** Diff = 97 bytes: the outcomes copy still says `7a. BOX / FLAG — LOW CONFIDENCE` (pre-fix wording), carries the review banner, and stamps 21:10:53Z instead of 21:49:10Z. It is not a second report. It is a review build that should be deleted once the entry page is signed off (`render_report_html.py` already documents it as "NOT written by this module").

## 1. Answers to the open questions in the notes

**2d vs 2a/2b/2c — can London-open become the one engine for §2?**
Partly. They are three *different* measurements over overlapping windows:

| Sub | Owner | Measurement | 2d carries it? |
|---|---|---|---|
| 2a | `tools/event_0900_0910_patterns.py` | 1-min FH/SH shape labels (CONTINUATION / REV_V_SHAPE / V_SHAPE / FH_*), SH/FH volume ratio | **No** — session morphology, not surge geometry |
| 2b | same records, `features.resistance/flow` | which minute the resistance / flow identity fires | **No** |
| 2c | reusable normalizer on `bars_15sec`, 08:58–09:15 | 0%-baseline normalized surge, peak minute, drop % of event range | **Yes, duplicated** |
| 2d | `tools/event_london_opening.py`, 15s, 08:45–09:15 + sell scan→09:35 | buildup length, surge vol ratio, peak minute, sell bar, fade end reason, sell % of buildup | — |

2c and 2d both publish a **peak-minute distribution on the same 15s bars over the same window** (2c: 09:00/09:01/…/09:14; 2d: the same minutes). That is the only true duplicate in §2. Proposal: **fold 2c into 2d** as the "normalized baseline" block (2d keeps its engine numbers and *adds* the 0%-baseline surge + broke-below-baseline count from the normalizer). 2a/2b stay as §2a (1-min morphology) — they measure the shape of the first ten minutes, which the London engine never looks at.

**3a "Final-drop timing" — what is it?**
Not an average. For each session, `event_0915_1000_patterns.py` slices 09:15–10:00 into nine 5-minute windows, labels each UP/DOWN/CHOP, sets `early_dir` from the first window, then walks **backwards** and records the label of the **last 5-minute window whose direction opposes `early_dir` and is not chop**. So it is the timestamp of *one* qualifying window per session (a single event), and the table is a histogram of those timestamps. Sessions with no opposing non-chop window have `final_drop = null` and silently drop out of the histogram — **the denominator is not printed**. That is a report defect: the table shows 17 counts summing to 17 by luck of this sample, but nothing guarantees it. Fix: print `n with final_drop / 17`.

**3a window — 45 min, not the hour.**
By design (`WINDOW_START 09:15`), because 3a was absorbed from the old "09:15–10:00 structure" analyzer. Proposal: re-window 3a to **09:00–10:00** (twelve 5-minute windows) so §3 covers the whole hour, with `early_dir` taken from the first window after 09:00. This changes every 3a rate → it is its own phase, and the old numbers are archived in the phase diff.

**3b boundaries — structure or time?**
Both, in a specific order. `tools/legs.py::measure_session` finds the session's absolute peak high, then classifies **purely by the peak's clock time**:
`09:00–09:15 → CLEAR_0900` · `> 09:35 → LATE_BUILD` · `< 09:00 → PRE_EVENT` · else (09:16–09:35) `BUILDING`.
So the label is a **time bucket of the peak**, not a structural verdict. The 15-tick leg detection is structural (15+ ticks from the 09:00 close, 3+ consecutive bars) but the phase label is not. The report currently says "A leg qualifies at 15+ ticks …" and prints a `Phase` table, which reads as if the phase came from the legs. Fix: one sentence — "phase = clock bucket of the session's absolute peak high" — and rename the column `Peak-time phase`.

**3b vs 3c — does 3b add anything?**
3c (20-tick, leg-relative, 08:45–10:00) is the better instrument; 3b (15-tick, baseline-relative) produces 27 legs/17 sessions and one label per session. They are explicitly *not* interchangeable (c8 says so). Proposal: keep both but demote 3b to a **three-line summary** under 3c (legs count, direction split, duration) and delete its duplicate duration/volume stats — or drop 3b entirely and keep its 15-tick count as one line. **Decision needed.**

**5b vs 5c spike threshold — same or different?**
Same ratio (`1.3x` of the trailing 30-min mean), **two implementations, two different answers**:
- `pipelines/volume_context.py::one_minute_spikes` — baseline from bars *inside* 09:00–10:00 only, so 09:00 has an empty prior and the first 30 minutes run on a starved baseline; contiguous bars collapse into one episode → **27 episodes**. *(Pre-retirement state — the local block was deleted on 2026-11-07; see the §0 historical note.)*
- `shared/spike_recurrence.py::mark_spike_bars` — fed from 08:00 so the 30-min baseline is warm; each bar marked individually then clustered → **65 spikes**.

So "spike threshold" and "spike ratio" are the same number, and the report publishes 27 rows above a 65-spike total. Fix: 5b calls `shared/spike_recurrence.mark_spike_bars` with the same 08:00 warm-up fetch, so 5b = the episodes *containing* those 65 spike bars. One detector, one count. That is the single biggest honesty defect in the report.

**HTML: how is it built, should it be split?**
Already split, and not by accident: `report_parser.py` (md → chart rows), `build_section_chart.py` (trailing-mean overlay, hover), `build_0910_chart.py` (focus figure), `render_report_html.py` = md→html helpers (L71–267) + CSS (L271–401) + `build_page` (L423) + `build_chart` (L452) + `render`/`write` (L471/496). The 4.9 MB is inline `plotly.js` + 17 sessions of 15s bars — not code bloat. **No further split needed.** Table vs chart are already separate functions; the only real coupling is `build_page(main_md, outcomes_md, fragment, …)` taking one chart fragment for the whole page.

**Recurrence on top of the main chart (7–9am style).** `build_section_chart.py` already returns a figure with the recurring-window band on the same axes; the entry page currently renders it below the tables. Move it to a single overlay figure above the tables in the HTML phase.

## 2. Phases (each is a checkpoint)

| # | Phase | Changes | Risk | Verify |
|---|---|---|---|---|
| P1 | **Delete the stale HTML duplicate** | rm reports/09-10am_outcomes.html; note in `run_section.py` that only `09-10am.html` is an artifact | none | full run EXIT 0, one .html in `reports/` |
| P2 | **Merge the two reports** | compose_outcomes.py chapters 1,2,5 become c9/c10/c11 inside `report_parts_v2`; ch3 give-back becomes a one-line "no metric yet — deferred"; ch4 anchor ladder stays a link. The outcomes report is retired | medium — new ORDER, new denominators | EXIT 0, `check_consistency` OK, chapter count 11, no outcomes report on disk |
| P3 | **Trim non-trading-time sections** | drop the §1 preamble paragraph, `Secondary analyzers`, `15-second comparison availability`, `Data-quality notes` from **both** md and html; keep `Scope & Coverage`'s one-line header + the module table only in the md | low | EXIT 0, html has no §1 body |
| P4 | **§2: fold 2c into 2d** | 2d gains the normalized-baseline block; 2c section removed; c2 ORDER 2a, 2b, 2c(=London) | medium — numbers must be identical, only relocated | diff shows moved lines only |
| P5 | **§3: re-window 3a to 09:00–10:00 + honest denominators** | `WINDOW_START` in `event_0915_1000_patterns.py`, print `final_drop n/17`, phase = peak-clock-bucket wording | **high** — changes 3a rates | diff every 3a rate, archive old table |
| P6 | **§5: one spike detector** | 5b uses `shared/spike_recurrence.mark_spike_bars` + 08:00 warm-up; 27→65 reconciliation printed once | **high** — numbers change | counts must reconcile: 5b rows ⊂ 65 |
| P7 | **§4 09:19 Drop → own HTML** | own reports/09-19_drop.html with its own chart (planned only — not built); md keeps a 3-line summary + link | medium | EXIT 0, new file, md links resolve |
| P8 | **HTML restructure** | chart overlay moved above tables; hover info copied from `07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` (info only, **not** the design); dark-grey background kept; recurring band on the main axes | medium | visual check at pixel level + EXIT 0 |
| P9 | **BOX/FLAG** | left parked; single note pointing at the uniform box-measurement tool | none | — |

**Not in scope:** anything that changes a detector threshold (1.3x, 15/20 ticks, 250% cap). Those stay event-owned; changing one is a separate study with its own denominator.

## 3. Working method (per the notes)

- Investigate → propose → **stop** → sign off → implement → verify, one phase at a time.
- Sub-agents are used for read-only investigation of a single phase (P2, P5, P6, P8 each have a well-bounded question), never for a write phase without a checkpoint.
- A phase is not "done" until `python run_section.py` prints `[check] OK` and the report diff has been shown.
