# 07:00 OPENING — everything we know

**GENERATED FILE — do not hand-edit.** Sections 1–3 come from `findings/07_00am_opening.json`; everything after them is *extracted* from four other evidence files by `render_07_00am_opening_index.py`. A figure that fails to match its source prints **NOT FOUND** with the file it was looked for in, so a stale or wrong citation cannot pass silently.

**Window:** 06:55/07:15 UTC · **Population:** 15 valid of 20 candidate dates · **Instrument:** NQ · **Resolution:** 1min · **All times UTC**

**This report is descriptive.** It says what shape the opening takes, not which way it goes. Direction in this section is chance and is not tradeable.

**Scope: the 07:00 opening window only (06:55–07:15 UTC).** This is NOT the section entry point — `reports/07-09am.html` is. Read this file when the question is specifically about the opening shape; everything else in 07–09am is in the main report.

---

## 1. What the 07:00 opening does

One shape per session, classified into three exhaustive states over the 06:55/07:15 window.

| state | what it is | sessions | rate |
|---|---|---:|---:|
| Single move — no counter-leg | one named leg | **3/15** | **20.0%** |
| **V / reverse V** — one leg then the opposite | two named legs in opposite directions | **5/15** | **33.3%** |
| Sequence of Vs — three or more alternating legs | three or more named legs | **7/15** | **46.7%** |

**The modal opening is not one reversal — it is 7/15 (46.7%) a sequence of reversals.** A clean single V accounts for 5/15 (33.3%).

Named legs per session: min 1, median 2, max 4.

---

## 2. Direction of the first leg

| first leg | sessions | rate |
|---|---:|---:|
| UP | 9/15 | 60.0% |
| DOWN | 6/15 | 40.0% |

> Direction is reported descriptively and is **not tradeable** in this section. A 60% / 40% split is a coin flip. Section-wide direction is UP 13/22; SMC BULL breaks agree with the next 10 bars 24/51, BEAR breaks 15/47.

---

## 3. Per-session rows

| date | state | legs | sequence | legs (UTC · dir · pts) |
|---|---|---:|---|---|
| 2026-07-30 | SEQUENCE_OF_VS | 3 | `DUD` | 06:57–07:01 D 23.75pt · 07:01–07:07 U 37.0pt · 07:07–07:10 D 50.25pt |
| 2026-08-03 | SEQUENCE_OF_VS | 3 | `UDU` | 07:00–07:05 U 26.25pt · 07:05–07:07 D 24.5pt · 07:07–07:12 U 29.0pt |
| 2026-08-04 | SEQUENCE_OF_VS | 3 | `UDU` | 07:01–07:03 U 15.0pt · 07:03–07:05 D 13.5pt · 07:05–07:08 U 21.75pt |
| 2026-08-07 | V_REVERSAL | 2 | `DU` | 07:01–07:03 D 12.0pt · 07:03–07:08 U 40.75pt |
| 2026-08-10 | SEQUENCE_OF_VS | 3 | `DUD` | 06:57–06:59 D 5.25pt · 06:59–07:02 U 17.25pt · 07:02–07:06 D 8.75pt |
| 2026-08-12 | SINGLE_MOVE | 1 | `U` | 06:57–07:04 U 15.0pt |
| 2026-08-13 | V_REVERSAL | 2 | `UD` | 07:01–07:06 U 17.5pt · 07:06–07:08 D 9.25pt |
| 2026-08-14 | SINGLE_MOVE | 1 | `U` | 07:04–07:10 U 10.75pt |
| 2026-08-17 | V_REVERSAL | 2 | `UD` | 07:00–07:07 U 28.5pt · 07:07–07:11 D 9.75pt |
| 2026-08-19 | SEQUENCE_OF_VS | 3 | `UDU` | 06:58–07:00 U 21.25pt · 07:00–07:09 D 36.5pt · 07:09–07:11 U 17.25pt |
| 2026-08-20 | SINGLE_MOVE | 1 | `U` | 06:58–07:11 U 64.25pt |
| 2026-08-21 | SEQUENCE_OF_VS | 3 | `DUD` | 07:01–07:05 D 13.75pt · 07:05–07:07 U 16.5pt · 07:07–07:09 D 14.25pt |
| 2026-09-01 | V_REVERSAL | 2 | `DU` | 06:57–07:05 D 44.0pt · 07:05–07:08 U 32.5pt |
| 2026-09-02 | V_REVERSAL | 2 | `DU` | 07:00–07:06 D 49.0pt · 07:06–07:09 U 19.25pt |
| 2026-09-15 | SEQUENCE_OF_VS | 4 | `UDUD` | 06:59–07:04 U 20.0pt · 07:04–07:06 D 30.0pt · 07:06–07:08 U 20.5pt · 07:08–07:11 D 17.5pt |

---

## 4. Every other measured figure about the opening

_Extracted below. `source` names the evidence file each row came from._

| measure | value | source |
|---|---|---|
| Buildup size (ticks) | median **118.0** | `…_tool_event_french_market_v4__per_session.md` |
| Sell as % of buildup | median **100.95**% (n=**8**/17) | same |
| Sell as % of buildup — suppressed sessions | 9 (buildup <14 ticks) | same |
| Qualifying buildups (≥40 ticks) | **14/17** (82.4%) qualify at ≥40 ticks | `07-09am_tools_study.json` · `tools.pre_london` |
| Peak → sell bar (post-peak stall) | median **6** min · range 1–13 min (n=**7**/17) · 8/17 sessions had both timestamps, 9/17 produced no sell bar | `07-09am_tools_study.json` · `tools.pre_london.per_session` |
| Resistance tag 07:16–07:19 | **11/17** (64.7%) · 18 total rejection hits | same JSON |
| `COORDINATED_SELL` phase | 7/17 | same |
| Volume recurrence 06:53–07:01 | **15/17** | `INVENTORY.md` §3.1 |
| Volume recurrence 07:00–07:03 | **17/17** (100%) ⚠️ round-hour artifact · local 1.70× · baseline 1.77× · max baseline 6.14× | `07-09am_tools_study.json` · `tools.volume_scanner.spike_areas` |
| Spike+break 07:00–07:06 | **10/17** · 1.6/day · up-first 5/16 | `07-09am_spike_measurements.md` §1 |
| **Survival of the move** | **0/2/14** H/P/F · consumed 100.0% | same |
| Give-back completes | **~07:30 (+20m)** | same |
| Move size when both fire | mean 38.6 · max 58.2 pts (section median 38.5) | same |

**Single most useful fact:** the opening almost always **gives itself back**. Median consumption in this range is 100.0% and **no leg was HELD** (0/2/14). That is the section's real, reproducible edge — and it is an **exit** edge, not an entry edge.

> ⚠️ **Round-hour caveat.** 07:00, 08:00 and 09:00 read 16–17/17 at 2.1–4.8× because a strictly trailing baseline straddles dead air at a session boundary. **Real signals read 13–15/17; artifacts read 16–17/17.** (INVENTORY §3.4)

---

## 5. Where each piece lives

| to answer | open |
|---|---|
| What shape was the opening, and what else is known? | **this file** |
| What did the pre-London tool say today? | `findings/pre_london_latest.json` (raw evidence — no human-readable report) |
| What happens across the whole section? | `reports/07-09am_spike_measurements.md` |
| Where does volume spike here? | `07-09am_spike_measurements.md` §3b · evidence `findings/07-09am_tools_study.json` |
| Is the opening a V, a 2-step, or neither? | `reports/07-09am_large_event_french_market_v4.md` |
| Has anything changed since last scan? | rerun `run_section.py` — the snapshot is overwritten |
| Is a finding tracked, and how do I run it? | `docs/INVENTORY.md` §5b · §3.4 |
| What is NOT measured? | `docs/INVENTORY.md` §2 |
| How accurate are our predictions? | `docs/prediction_protocol/2026-10-01/PREDICTIVE_SCORECARD.md` |

### The directional cell — the one door that is not locked

§4 and §9 report direction as chance. **That is true for the section
and false at 08:00.** The start-of-hour engine is the only place a
directional read survives, and it is the only reason to read a clock here:

| question | open |
|---|---|
| Is 08:00 UP more often than chance, and does it survive tolerance? | `../report_start_of_hour.md` §1 (anchor-tolerance ladder) |
| Does conditioning on volume make it stronger? | `../report_start_of_hour.md` §2 (the surviving form) |
| Is the move after it given back? | `../report_start_of_hour.md` §3 |
| How many legs does the whole session take? | `../report_start_of_hour.md` §4 |
| Does the pre-anchor padding lead or lag the event? | `../report_start_of_hour.md` §5 |

### Cross-hour context — read before trusting any single hour

| question | open |
|---|---|
| Which hours move, and which wander? | `../report_start_of_hour_all_sections.md` §2 (all six anchors) |
| Does one hour predict the next? | `../report_start_of_hour_all_sections.md` §3 (correlation vs shuffled null) |
| Is 08:00 unusual after correcting for six hours searched? | `../report_start_of_hour_all_sections.md` §4 (Bonferroni) |
| Does consumption vary by hour? | `../report_start_of_hour_all_sections.md` §5 |

### Where the shape ladder came from

| question | open |
|---|---|
| What is the full shape ladder, and why is `2_SAME` impossible? | **§8 of this file** — the six dead ends and their cause |
| Why did the two-step V fail six times? | `docs/prediction_protocol/2026-10-01/PREDICTIVE_SCORECARD.md` §4 |
| What protocol governs a replay test? | `docs/prediction_protocol/2026-10-01/README.md` |
| Where is the archive of the retired attempts? | `../../.retired/20261003_213000/` |

---

## 6. Regenerating

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open
python run_section.py --only opening   # the shape ladder + this report
python run_section.py --reports-only   # re-render, no rescan
python run_section.py --check          # exits 2 on drift
```

**Pipeline:** `scan_07_00am_opening.py` → `findings/07_00am_opening.json` → `render_07_00am_opening_index.py` → this file.

---

## 7. Known gaps in OUR OWN 07:00 coverage

_Authored prose — not extracted._

| gap | consequence | fix |
|---|---|---|
| **Coverage starts at 07:00** | the 06:45–07:00 leg of the buildup has no cross-day consumption row, no give-back clock, no recurrence denominator — single-session tool only | PLAN P1 |
| **Six orphan fields** | `peak_vol_ratio`, `sell_vol_ratio`, `sell_range_ticks`, `buildup_duration_min`, `peak_body_pct`, `total_drop_ticks` — emitted, **zero cross-day distributions** | PLAN P2 |
| **Resistance tag window is hard-coded** | scans 07:16–07:19 only; returned `false` on the probe day when the real rejection formed later | PLAN P8 |
| **Two tools disagree** | the same leg reads 37.3pt @07:07 (pre-London) or 30.0pt @07:04 (start-of-hour). **Never mix their numbers.** | PLAN P6 |
| **`n=8` reads like `n=17`** | the best forward metric rests on 8 sessions; the rest were suppressed | PLAN P4 |
| **Shape ladder has no null model** | the three states partition the sample, so none is a *predictive* claim | open |

---

## 8. The two-step V investigation — closed

_Authored summary. Full record in `docs/prediction_protocol/2026-10-01/`._

| attempt | gate | result |
|---|---|---|
| step count, window-wide | — | P=0.598 — chance |
| step count, event-anchored | — | probe bug, **fixed** |
| two-step V | consumption ≥ X% | 17/17 at X≤60, **P=1.000** |
| two-step V | magnitude ratio ≥ X | 13/17 flat, P=0.613 |
| `2_SAME` state | same direction | **0/15 by construction** |
| shape ladder | leg count | ✅ **shipped** — §1 above |

**Why:** consecutive pivot legs **always alternate by construction**, and counter-legs are typically the same size as the legs they retrace (median ratio **0.98**). There is no boundary in this data to find.

---

## 9. If you have 60 seconds

1. **Shape** — sequence of Vs **7/15** (46.7%), the modal opening
2. **Will it survive?** — H/P/F **0/2/14** in this range
3. **Take profit** — give-back completes **~07:30 (+20m)**
4. **Direction?** — chance. Do not trade it alone.
5. **The exception** — 08:00 is the only hour with a directional read; §5 points to it. Do not trade this window alone.

---

## 10. Exclusions

| date | reason |
|---|---|
| 2026-07-31 | INCOMPLETE (0 bars) |
| 2026-08-05 | INCOMPLETE (0 bars) |
| 2026-08-06 | NO_LEGS (status=NO_LEGS) |
| 2026-08-11 | INCOMPLETE (0 bars) |
| 2026-08-18 | NO_LEGS (status=NO_LEGS) |

> exclusions are stated states, not zeros; NO_LEGS is distinct from a zero count.

---

*Generated by `render_07_00am_opening_index.py`. Sections 1–3 from `findings/07_00am_opening.json`; section 4 extracted from four evidence files. The JSON is the authority; this Markdown must never be hand-edited.*
