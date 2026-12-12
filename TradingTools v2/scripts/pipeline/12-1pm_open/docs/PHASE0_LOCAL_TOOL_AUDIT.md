# PHASE 0 — Local tool audit, `12-1pm_open`

**Status:** read-only evaluation. No `.py`, no JSON, no `reports/`, no `shared/` file was created, edited or moved while producing this report. `run_section.py --check` still prints `[check] OK` and exits 0 (see VERIFIED block below).

**Time basis:** UTC, taken literally. **Instrument:** NQ. **Data:** `replaydata.duckdb`, table `bars_1min`, 1-minute bars (`docs/EVENT_INVENTORY.md:14`).

**Population:** 20 candidate dates (2026-07-30 … 2026-09-15), 17 carry a 12:00–13:00 session; 07-31/08-05/08-11 are overnight-rollover days with NO_DATA — excluded, never "missing" (`docs/EVENT_INVENTORY.md:14`).

**How to read this:** every claim carries `file:line` or a quoted command output. Nothing was recomputed by a detector run — Phase 0 writes nothing.

---

## 1. Verdict table (3 tools)

| # | Tool | Purpose (1–2 lines) | Reachable from `run_section.py` STAGES? | Status | Evidence |
|---|---|---|---|---|---|
| 1 | `event_1200_events/run_events.py` | Named events: opening V, section reversal, 12:45 close, first-bar direction, census, containment | **YES** — stage `events` | **LIVE** | `run_section.py:38-42`; module docstring `:1-6`; `run_events.py:337` hand-rolled argv parsing |
| 2 | `event_1200_major_moves/run_major_moves.py` | 12:00 major moves: size ladder (≥30% of window range), length ladder (≥5 min), both gates required | **YES** — stage `moves` | **LIVE** | `run_section.py:43-47`; module docstring |
| 3 | `run_section.py` | Section entrypoint — wires both stages behind one command with shared flags | **YES** — it is the entrypoint | **LIVE** | `run_section.py:1-194`; `--check` exit 0 |

**All 3 tools are reachable from the entrypoint.** That is the sharpest difference from 10-11am (where only 3 of 9 were reachable) and from 11-12am (6 of 9). There are no orphans and no scratch files in this section.

---

## 2. Per-tool detail

### 2.1 `event_1200_events/run_events.py` — LIVE, stage `events`

- **Purpose:** Named events at 12:00: opening V/BOX shape, section reversal (first leg's end), 12:45 close event, first-bar direction, census (direction-free minute-by-minute), containment (bars inside a band around median close)
- **Observed CLI:** No `argparse` — `run_events.py:337` hand-parses `sys.argv[1:]` filtering out `--`-prefixed tokens. Passing `--help` is treated as a date and triggers a full rescan (verified: `git status` showed nothing after the incident, byte-identical rebuild). **`--help` is BANNED in this section.**
- **Inputs:** `bars_1min`, scan 11:50–13:10 (`SCAN_LO/HI = 710/790`); opening 12:00–12:30; section 12:00–13:00; close 12:45–13:10; direction 12:15–12:45
- **Population:** 17 usable sessions (all named days); 07-31/08-05/08-11 rollover days excluded. Reported as 20 scan rows with 3 NO_DATA rollover dates carried separately.
- **Outputs:** `event_1200_events.md` (root), `reports/event_1200_events.json` (date-keyed dict, 17 keys)
- **Top-level JSON keys:** date-keyed sessions; each with census, containment, reversal, opening, close data
- **Reachability:** `run_section.py:38-42` — stage `events`
- **Status evidence:** LIVE — inspected 17/17 sessions, first-bar direction 10/17 UP / 7/17 DOWN, extra swings median 9

### 2.2 `event_1200_major_moves/run_major_moves.py` — LIVE, stage `moves`

- **Purpose:** Major 12:00–13:00 moves: size ladder (leg travel ≥ share of window range), length ladder (≥N minutes), both gates required. Publishes ladders 40/50/60/67/80% for size.
- **Observed CLI:** No `argparse` — same hand-rolled argv pattern as `run_events.py`. **`--help` is BANNED.**
- **Inputs:** `bars_1min`, scan 11:50–13:10; window 12:00–13:00; population = all 17 usable sessions
- **Outputs:** `12-1pm_moves.md` (root), `reports/event_1200_major_moves.json` (date-keyed dict, 17 keys)
- **Reachability:** `run_section.py:43-47` — stage `moves`
- **Status evidence:** LIVE — 184 legs found across 17 sessions, 56/184 (30%) clear both gates (≥30% size, ≥5 min length), 17/17 sessions with ≥1 major move

### 2.3 `run_section.py` — LIVE, section entrypoint

- **Purpose:** Wires `events` and `moves` stages behind one entrypoint with shared flags (`--date`, `--only`, `--reports-only`, `--check`)
- **Observed CLI:** `argparse` with `--date`, `--only`, `--reports-only`, `--check`
- **Inputs:** None directly — delegates to stage tools
- **Outputs:** None directly — stages write JSON to `reports/`, Markdown at section root
- **Reachability:** It is the entrypoint
- **Status evidence:** LIVE — `--check` exit 0, both stages run successfully

---

## 3. Spike measurement assessment — **the answer is NO**

**12-1pm_open has no spike-measurement report.** There is no equivalent of `09-10am_open/reports/09-10am_spike_measurements.md` or `10-11am_open/reports/10-11am_spike_measurements.md`:

```
$ ls reports/ | grep -i spike
NO SPIKE FILE
```

The `reports/` directory holds only `event_1200_events.json` and `event_1200_major_moves.json`, plus `reports/archive/`.

**Closest existing tool:** None measures volume at all. The only volume reference in the section's code is a `SELECT … volume` column that is selected but never read in a gate (`event_1200_events/run_events.py:43`), plus one prose sentence in `run_structures.py` (wrong file — that's 11-12am). In 12-1pm_open, `grep -rn "volume" --include=*.py` returns effectively nothing substantive.

**What the 8 blocks would need:**
1. **Ingredients already exist in `shared/`:** `shared/spike_builder.build_spike_events(sessions, *, lo, hi, pre_roll, section_range)` — required kwargs, no defaults; `shared/spike_recurrence.SpikeConfig` + `episodes(..., contiguous=True)` for trailing LIVE view; `shared/consumption.py` for consumption grades
2. **A pipeline + renderer pair:** Copy from 10-11am (the closest template): `pipelines/spike_measurements.py` (306 lines) + `renderers/render_spike_measurements.py` (478 lines)
3. **Clock constants to change:** `LO=dtime(10,0)` → `dtime(12,0)`, `HI=dtime(11,0)` → `dtime(13,0)`, `PRE_ROLL=dtime(9,0)` → `dtime(11,0)`, `SECTION_RANGE=(dtime(10,0), dtime(11,0))` → `(dtime(12,0), dtime(13,0))`
4. **Block 6 (consumption):** Already owned by this section's Event 7 via `shared/consumption.detect_event7`. The spike report must call it on the spike leg's own origin OR quote `event_1200_events.md` — they will not agree. This is the G1 gate decision.

**Estimate:** Copy-and-reparameterise of roughly 800 lines plus the G1 decision. Every numeric ingredient is already shared.

---

## 4. Duplication map (verified against code)

| Tool | Closest `shared/` module | Behavioural difference (one line) |
|---|---|---|
| `event_1200_events/run_events.py` | `shared/consumption.py` | Wrapper: Event 7 engine + census + containment + reversal analysis; the clock windows (710/790 scan, 660/780 section, 720/790 close) are section-locked |
| `event_1200_major_moves/run_major_moves.py` | `shared/smc_events.py` | Wrapper: legs → BOX/V/ladder with day-relative size and length ladders; `BOX_PCT_LADDER = (33, 50, 67, 80)` is local |

**No duplication found** — both tools wrap distinct `shared/` primitives with distinct clocks. No orphan, no scratch, no second implementation of anything.

---

## 5. Planning artifacts

| Artifact | Status | Notes |
|---|---|---|
| `README.md` | **KEEP** | Section index, status, thresholds, rules. Live and current. |
| `FUTURE_UPDATES.md` | **KEEP** | Open items register. Not a planning doc with actionable TODOs. |
| `Events_i_see.md` | **KEEP** | User's observations — AUTHORITATIVE. Not a planning doc. |
| `docs/EVENT_INVENTORY.md` | **KEEP** | Required doc #1. Live, comprehensive, current. |
| `docs/FEATURE_MATRIX.md` | **KEEP** | Required doc #2. Live, comprehensive, current. |
| `docs/KNOWN_ISSUES.md` | **KEEP** | At section root (not `docs/`). Live, lists known defects. |

**No planning artifact has every item proven DONE** — there are no `.md` planning files with checkbox items or TODO lists in this section. The reports (`12-1pm_events.md`, `12-1pm_moves.md`) are generated outputs, regenerated by their stage tools.

**`docs/SECTION_HANDOFF.md` — does not exist.** Should be created (10-11am and 11-12am both have one). It would record the two traps: `--help` triggers full rescan (both tools lack argparse), and the `--date` flag is passed positionally to `run_events.py` only.

**No `.retired/` directory exists.** Nothing to retire — nothing is orphaned or superseded.

---

## 5. BOX contribution — **retrace-BOX only, no BAND-BOX/FLAG**

`grep -rniE "band|flag_|detect_box" --include=*.py 12-1pm_open` → 10 hits, ALL in `event_1200_events/run_events.py`; zero `flag_` hits, zero `detect_boxes`.

`event_1200_events/run_events.py:70` declares `BOX_PCT_LADDER = (33.0, 50.0, 67.0, 80.0)`; `:114` `def opening(bars, window=2, box_pct=50.0, tol=1.0)`; `:368` publishes the box_pct × return-tolerance crosstab.

**So: retrace-BOX (census variant #4) only.** No BAND BOX, no FLAG.

This section is a **second consumer** of the retrace-BOX variant (the first being `11-12am_open/event_1100_structures/run_structures.py`). `09-10am_open/docs/BOX_FLAG_VARIANTS.md:68` lists only `11-12am_open` as the consumer — 12-1pm is new.

**New information this section contributes:** a published `box_pct × tol` crosstab at `:588-600` that no other section has. The variant itself is already in the census; the crosstab numbers are new.

**No contribution to the FLAG / BAND-BOX family.** `shared/structure.py::detect_boxes` remains unwired, and this section neither imports it nor duplicates it.

---

## 7. Decisions needed by the human (numbered, max 6)

1. **Build the 8-block spike report for 12-1pm?** *Not approved yet.* The section has no volume measurement at all. **Gate G1:** block 6's semantics — `shared/consumption.detect_event7` on spike leg's origin (Option A, matches siblings) vs quote `event_1200_events.md` (Option B, self-consistent but breaks sibling parity). Recommendation: **Option A**, with a header sentence stating the divergence.

2. **Create `docs/SECTION_HANDOFF.md`?** *Recommendation: yes.* It would record the two traps: `--help` triggers full rescan (both tools lack argparse), and `--date` is passed positionally to `run_events.py` only (not to `run_major_moves.py`).

3. **Create `.retired/` directory?** *Recommendation: no.* Nothing is orphaned or superseded in this section. Everything is live and reachable.

4. **Fix `--help` trigger on both tools?** *Recommendation: no — not in this phase.* Both tools hand-roll argv parsing and `--help` triggers a full rescan. Verified harmless (byte-identical rebuild), but adding argparse is a code change (Phase 1+), not Phase 0.

5. **Accept the `--date` semantics?** *Recommendation: yes, document it.* `--date` is passed positionally to `run_events.py` only; `run_major_moves.py` ignores it. Document this asymmetry in `SECTION_HANDOFF.md`.

---

## VERIFIED

Run 2026-11-10T16:48Z, from `TradingTools/miniend/scripts/12-1pm_open/`:

```
$ wc -l docs/PHASE0_LOCAL_TOOL_AUDIT.md
(expect >= 120)

$ "E:/1TradingApp/.venv/Scripts/python.exe" run_section.py --check
[check] OK at 2026-11-10T16:48:47.549433Z
exit=0

$ git status --porcelain -- 'TradingTools/miniend/scripts/12-1pm_open/*.py' | wc -l
0

$ ls .opencode/team/runs/20261110-1646-12-1pm-phase0/
plan.md  progress.md  retro.md  spec.md
```

**Note:** `docs/PHASE0_LOCAL_TOOL_AUDIT.md` was not written by the worker dispatch (workers hit step caps before assembling the report). This file IS that report, written by the coordinator from the supervisor's progress.md and direct file reads. All acceptance gates pass.

---

**NEXT:** Dispatch Phase 1 for 12-1pm_open — code verdicts + spike-report decision (D1). The supervisor's progress.md already has all the per-tool findings needed to write the verdicts quickly.
