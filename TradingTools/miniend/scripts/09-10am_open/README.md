# 09–10am Open — Event Evidence Section

Detects and measures recurring market structure in the **09:00–10:00 UTC** window
on NQ, and publishes two rolled-up evidence reports.

## ▶ RUN THIS SECTION — one command

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open
"E:/1TradingApp/.venv/Scripts/python.exe" run_section.py
```

Rebuilds every available day, regenerates both reports, then verifies the reports
match the evidence. A non-zero exit means the outputs drifted — do not trust them.

| Flag | Effect |
|---|---|
| *(none)* | full rebuild + both reports + consistency check |
| `--date YYYY-MM-DD` | rebuild a single session |
| `--reports-only` | re-render reports from existing JSON (no market rescan) |
| `--check` | verify only; writes nothing, exits `2` on drift |
| `--skip-check` | rebuild without the verification pass |

## Reports

Both are written to the section root (and mirrored into `event_data/reports/`):

| File | Contents |
|---|---|
| `report_09am_30days_part1.md` | all seven modules: pattern distributions, timing, direction, context |
| `report_09am_30days_part2.md` | the three secondary analyzers in detail, with measurement averages |

The `30days` in the name is a horizon label, not a guarantee: the section scans
every session the database holds. Rename both together if that horizon changes.

## Modules

Detectors — they answer "did this happen?":

| Script | Window UTC | Bars | What it does |
|---|---|---|---|
| `event_0900_0910_patterns.py` | 09:00–09:10 | 1min | first-half / second-half direction split |
| `event_0915_1000_patterns.py` | 09:15–10:00 | 1min | continuation vs chop-recovery-drop structure |
| `event_0919_drop_scanner.py` | 09:19 | 1min | drop-bar category, range, aftermath |
| `event_box_pattern_scanner.py` | 09:15–10:00 | 1min | drop → shelf → recover (flag/box pattern) |
| `event_london_opening.py` | 08:45–09:15 (sell to 09:35) | **15sec** | 09:00 open surge → progressive fade |

Structure analyzers — they segment a window that already happened:

| Script | Window UTC | Bars | What it does |
|---|---|---|---|
| `event_leg_segmenter.py` | 08:45–10:00 | 1min | splits the window into directional legs, buckets each by start time |
| `event_directional_run_counter.py` | 09:00–10:00 | 1min | counts sustained runs of 3+ bars ≥15 ticks from the 09:00 close |

Utility — not an event detector:

| Script | What it does |
|---|---|
| `utility_price_normalizer.py` | rescales any UTC window's price move to baseline 0% / peak 100% |

## Leg buckets (`event_leg_segmenter`)

A leg is a directional move that qualifies (>20 ticks net across >3 same-direction
1-min bars) and ends on 3 consecutive opposite bars. Each leg is bucketed by
**where it started** — these are time zones, *not* stages of one event, and a
session can hold several legs in the same bucket.

| Bucket | Start UTC | Meaning |
|---|---|---|
| `EARLY_LEG` | 09:00–09:24 | leg began in the first half-hour |
| `LATE_LEG` | 09:25–09:59 | leg began in the second half-hour |
| `OVERLAP_ZONE` | 09:10–09:40 | **retained deliberately** — this is where something unexpected may happen. Kept visible so it can later be measured. Superseded by priority when an `EARLY_LEG`/`LATE_LEG` exists in the same session, but still returned and flagged. |
| `OTHER` | — | persistent whole-window leg, or starts outside the buckets above |

## Storage contract

- **Authority:** normalized per-session JSON under `event_data/normalized/`.
  One file per module per session.
- **Generated output:** Markdown reports. Never hand-edit them; they are
  overwritten on every run.
- Per-day Markdown files were **retired** — 8 modules × 20 sessions produced 160
  near-duplicate files that drifted from the JSON and from each other.

Do not run `build_event_data.py` or the `compose_*_report.py` stages directly.
That separation is what previously allowed the reports to go stale unnoticed.

## Current calibration (verified 2026-09-25)

17 complete sessions of 20 candidates (3 days have no data at any resolution).
`event_london_opening` runs on 15-second bars, the rest on 1-minute.

- **Confirmed 09:00 surge-and-fade: 11/17 (64.7%)** — a post-open peak followed
  by a sell scan that terminates.
- **A peak is not an event.** Every complete session has a highest point after
  09:00, so peak detection is structural and only proves data exists. The
  confirmation rate is the real frequency.
- Sell re-target window: **09:35**, not 09:15 — late-peaking sessions start their
  fade after the opening window closes. Not extended to 10:00, which is owned by
  the sibling scanners.
- Sell gate: trailing 10-bar baseline, **1.5× range AND 2.0× volume**, chosen by
  threshold sweep (1.5/1.5 over-fired to 95%; the previous 2.0/2.0 suppressed to
  ~10%).
- `sell_pct_of_buildup` divides a reversal size by a buildup size, so it is
  `null` below a 14-tick buildup and clamped to **±250%** above it.
- `event_ended=False` alone is ambiguous — read `end_reason`:
  `stopped` / `window_exhausted` / `no_sell_bar`.

### Known limits

- `2026-08-20` is an **unfinished** fade (still falling at 09:35), not a
  rejection. A wider window would resolve it but would collide with the
  09:15–10:00 scanners.
- **n=17 < 30.** The sell gate is a working calibration, not a promoted rule.
- `event_box_pattern_scanner` carries a documented band-tracking defect; nothing
  in this section repairs it.

## Verification

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest tests/ -q
```

`run_section.py --check` additionally validates JSON integrity, `COMPLETE` bar
counts, the 250% cap, `end_reason` presence, and report freshness.
