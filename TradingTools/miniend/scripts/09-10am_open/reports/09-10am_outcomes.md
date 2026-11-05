# 09–10am OUTCOMES — companion report

> 17 usable sessions, UTC, evidence = findings/outcomes_0910.json + event_data/normalized/outcomes/ (instrument NQ, generated 2026-11-05T21:49:10Z).

Companion to `09-10am.md`, not a replacement: the eight chapters there carry the event structure, these five carry its outcomes. Every figure below is read from the staged evidence; nothing is recomputed in the renderer.

## 1. Consumption — did the wide move get given back?

This chapter extends chapter 3 (Legs & Phase) of `09-10am.md`: that chapter names the phase and the leg, this one grades whether the wide move was given back inside the scan window. The grade is the shared `shared/consumption.py` one — HELD below 50 %, PARTIAL from 50 % up to 100 %, FULL at or above 100 % of the wide move.

| Consumption label | Sessions graded (n = 15) |
|---|---:|
| HELD | 5 |
| PARTIAL | 5 |
| FULL | 5 |

HELD: 5 of 15 graded sessions (17 usable sessions in total). PARTIAL: 5 of 15 graded sessions (17 usable sessions in total). FULL: 5 of 15 graded sessions (17 usable sessions in total).

In other words 15 of the 17 usable sessions could be graded at all; the rest are listed next rather than silently dropped from the population.

Window caution: consumption searches 09:00–09:45, while chapter 2's peak window ends at 09:35, so a session can carry a consumption grade here and still be NO_PEAK there (2026-08-17 is the one instance: its leg peaks after 09:35).

Ungraded sessions, kept visible: 2026-08-10 — NO_WIDE_EVENT; 2026-09-15 — NO_WIDE_EVENT.

## 2. Post-window resolution past 09:35

Origin is the open of the first bar at or after 09:00. Across the peak window 09:00–09:35 the larger of the up excursion (highest high minus origin) and the down excursion (origin minus lowest low) picks the leg; if that larger excursion is under 0.1 % of the origin the session is NO_PEAK, with no extreme and no timing. For an UP leg the first post-window bar that closes at or below the origin is RESOLVED_DOWN, and the first that trades above the leg extreme is RESOLVED_UP; whichever arrives first wins. A DOWN leg is mirrored. If neither happens between 09:35 and 10:30 the session is CHOPPED.

| Resolution label | Sessions (n = 17) |
|---|---:|
| RESOLVED_DOWN | 6 |
| RESOLVED_UP | 8 |
| CHOPPED | 1 |
| NO_PEAK | 2 |

RESOLVED_DOWN: 6 of 17 sessions. RESOLVED_UP: 8 of 17 sessions. CHOPPED: 1 of 17 sessions. NO_PEAK: 2 of 17 sessions.

Timing exists only for sessions that actually resolved: 14 of 17 sessions carry a time, and the median time to resolve for those 14 sessions is 4 minutes after 09:35. CHOPPED and NO_PEAK sessions are uncounted in that median by construction.

## 3. Give-back timing

For every session with a leg, the give-back print is the furthest retrace against the leg after the peak window: the lowest low for an UP leg, the highest high for a DOWN leg, first bar achieving it. Only NO_PEAK sessions are excluded from this measurement, which leaves 15 of 17 usable sessions as the denominator.

The median give-back clock time is 09:52 UTC, measured across the 15 sessions with a leg. That figure is a median of minute-of-day across those sessions, not one session's turn — it says where the middle give-back print lands on the clock, not what any single day did.

The median lag from the leg extreme to the give-back print is 28 minutes, again over the 15 sessions with a leg. Extreme-relative lag and clock time answer different questions: a late clock can still sit close to the extreme, and an early clock can sit far from it.

## 4. Anchor ladder 09:00 / 10:00 (link-only)

The 09:00 and 10:00 anchor ladder, together with the first-bar UP/DOWN measurement against those anchors, is owned by the start-of-hour report: [report_start_of_hour_all_sections.md](../../07-09am_open/reports/report_start_of_hour_all_sections.md).

It is deliberately NOT re-derived here. This chapter publishes no rate and no denominator at all — not a zero, not an unavailable marker, simply nothing — because the measurement already lives at the path above and a second copy would be a second source of truth. Read the owner file for the ladder and the first-bar direction; read this report for consumption, resolution and give-back only.

## 5. Per-session roster

One row per usable session, in date order, read from `event_data/normalized/outcomes/`. A dash means the field does not exist for that session (an ungraded wipe, an untimed resolution, or no leg to give back).

| Date | Consumption | Wipe % | Resolution | Time to resolve (min) | Give-back (UTC) | Lag from extreme (min) |
|---|---|---:|---|---:|---|---:|
| 2026-07-30 | HELD | 35.3 | RESOLVED_UP | 2 | 09:57 | 24 |
| 2026-08-03 | FULL | 100 | RESOLVED_UP | 21 | 10:00 | 26 |
| 2026-08-04 | FULL | 100 | RESOLVED_DOWN | 1 | 10:17 | 56 |
| 2026-08-06 | FULL | 100 | RESOLVED_UP | 0 | 09:38 | 28 |
| 2026-08-07 | PARTIAL | 51.3 | RESOLVED_UP | 27 | 09:38 | 4 |
| 2026-08-10 | NO_WIDE_EVENT | — | NO_PEAK | — | — | — |
| 2026-08-12 | HELD | 49.5 | RESOLVED_UP | 15 | 09:35 | 12 |
| 2026-08-13 | FULL | 100 | RESOLVED_UP | 6 | 09:52 | 35 |
| 2026-08-14 | PARTIAL | 57.6 | RESOLVED_UP | 0 | 10:00 | 55 |
| 2026-08-17 | HELD | 46 | NO_PEAK | — | — | — |
| 2026-08-18 | PARTIAL | 60.1 | RESOLVED_DOWN | 44 | 09:35 | 10 |
| 2026-08-19 | PARTIAL | 80.7 | RESOLVED_DOWN | 31 | 10:27 | 76 |
| 2026-08-20 | PARTIAL | 56.4 | RESOLVED_DOWN | 0 | 10:10 | 36 |
| 2026-08-21 | FULL | 100 | RESOLVED_UP | 6 | 09:51 | 28 |
| 2026-09-01 | HELD | 17.8 | RESOLVED_DOWN | 2 | 09:35 | 6 |
| 2026-09-02 | HELD | 19.2 | RESOLVED_DOWN | 0 | 09:55 | 50 |
| 2026-09-15 | NO_WIDE_EVENT | — | CHOPPED | — | 09:38 | 27 |

---

Evidence: `findings/outcomes_0910.json` plus `event_data/normalized/outcomes/` (one record per session). Population: 17 usable NQ sessions, UTC throughout. This is descriptive measurement of what the sessions did — not a trading signal, and not a forecast.

