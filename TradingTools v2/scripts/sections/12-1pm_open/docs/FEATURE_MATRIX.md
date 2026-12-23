# 12–1pm FEATURE MATRIX — what exists, what to borrow

**Purpose:** so nobody reinvents a wheel. Every capability that could serve
12–1pm, whether it exists, where it lives, and whether it is *shared* or
*section-locked*. Read this before writing a new detector.

**All times UTC.** All windows half-open `[lo, hi)`. Prices in **POINTS**.
Instrument NQ. Source `E:/1TradingApp/TradingTools v2/data/duckdb/replaydata.duckdb`.

---

## 0. How to use this file

1. Look up the question in §1.
2. If a ⭐ **SHARED** row exists → **import it**. Never copy it.
3. If a 🔒 **section** row exists → read its source, then import `shared/`
   underneath it. Do not fork the section folder.
4. If the answer is **NOT BUILT** → that is a legitimate answer. Say it.

---

## 1. Capability matrix

| # | Capability | Status | Location | Reuse | Note |
|---|---|---|---|---|---|
| 1 | **Session population** | ❌ REMOVED | `shared/population.py` | ⭐ **SHARED** | `usable_sessions()` → the canonical **17 usable sessions**, rollover days excluded. Never a date literal |
| 2 | **Start-of-hour event** | ✅ BUILT | `shared/start_of_hour.py` | ⭐ **SHARED** | 12:00 anchor declared in `shared/anchors.py`. Padding, event, leg count, first-bar sign, countermove |
| 3 | **Consumption / give-back** | ✅ BUILT | `shared/consumption.py` | ⭐ **SHARED** | `find_wide_event`, `measure_wipe`, `grade_wipe`, `section_wipe`, `count_secondary_attempts`. Capped at 100% |
| 4 | **Zigzag legs** | ✅ BUILT | ~~`shared/zigzag.py`~~ | ⭐ **SHARED** | `detect_zigzag`, `ZigzagConfig` — reversal points, confirm bars, wick guard, min leg size |
| 5 | **Structure breaks (BOS/CHoCH)** | ✅ BUILT | ~~`shared/smc_structure.py`~~ | ⭐ **SHARED** | `structure_breaks()`, `swings()`. Emits `bos_bullish`/`bos_bearish`/`choch_bullish`/`choch_bearish` — **direction-qualified keys, never flat `bos`** |
| 6 | **Legs, boxes, ladders, direction** | ✅ BUILT | `shared/smc_events.py` | ⭐ **SHARED** | `build_legs()`, `classify()`, `market_direction()`, `ladder_count()`, `analyse()` |
| 7 | **Return-to-origin / containment** | ✅ BUILT | `shared/returns.py` | ⭐ **SHARED** | `return_to_origin()`, `containment()`, `minute_census()`. ⚠️ `containment` is an **absolute-point band, not day-relative** |
| 8 | **Phase decomposition** | ✅ BUILT | `shared/event_phase.py` | ⭐ **SHARED** (with a caveat) | Four-phase read, normalized by the pre-window range. ⚠️ **hardcodes `EVENT_MIN = 660`** — it is 11:00-specific. Re-parameterise, do not import blindly |
| 9 | **Volume spikes / recurrence** | ✅ BUILT | `shared/spike_recurrence.py` | ⭐ **SHARED** | `mark_spike_bars()`, `session_spikes()`, `find_recurring_windows()` (complete-linkage) |
| 10 | **Coverage + missing bars** | ✅ BUILT | `shared/coverage.py` | ⭐ **SHARED** | `expected_timestamps()`, `coverage()` |
| 11 | **30-min features + baselines** | ✅ BUILT | `market_features_30m` (DB) | ⭐ **SHARED** | 06:00–13:30 UTC, 17 sessions. Built and verified by the 09–10am section — **do not extend** |
| 12 | **12:00 opening V + counter-leg** | ✅ BUILT | `pipelines/run_events.py` | 🔒 section | The user: *"rarely happens not to have this kind of structure"*. Scale and speed vary; labels are shape-based |
| 13 | **Section reversal (12:30 middle)** | ✅ BUILT | ↑ same | 🔒 section | Success = return to origin **held ≥15 min**. ⚠️ the SIDE must hold, never the LEVEL |
| 14 | **The 12:45 close event** | ✅ BUILT | ↑ same | 🔒 section | Five user questions, answered in report §4 |
| 15 | **12:00 major moves** | ✅ BUILT | `pipelines/run_major_moves.py` | 🔒 section | Separate move study |
| 16 | **Start-of-hour parity harness** | ✅ BUILT | *(pattern retired — the harness was deleted 2026-10-10; build against `shared/start_of_hour.py` instead)* | ⭐ **SHARED** (method) | Run new core vs a legacy tool, classify each difference as *disagreement* / *definitional* / *defect* |
| 17 | **Section runner** | ✅ BUILT | `12-1pm_open/run_section.py` | 🔒 section | One command: rebuild → reports → `--check` exits 2 on drift |
| 18 | **12:30 ±5min "turn" gate** | ❌ **DROPPED** | — | — | Two definitions both read 0/17 in **opposite** directions — a structural artifact. Keep the first-leg reading as the better *measurement*; never judge the turn |
| 19 | **Level / resistance recurrence** | ❌ not built | — | — | No cross-day level clustering for this window |
| 20 | **News / causal trigger** | ❌ out of scope | — | — | By user decision. Do not imply one exists |
| 21 | **L2 / book depth** | ⚠️ present, unused | `l2_snapshots_1sec` | — | Data exists; nothing in this section reads it |

---

## 2. The borrow list for 12–1pm, in build order

| Step | Report | Ingredients (all shared) | Status |
|---|---|---|---|
| 0 | `run_section.py` | the 09–10am runner pattern | ✅ build |
| 1 | **Start-of-hour 12:00** | #2, #9 | ✅ importable now |
| 2 | **Consumption after the event** | #3 | ✅ importable now |
| 3 | **Structure map** | #5, #6 | ✅ importable now |
| 4 | **Leg count / shape** | #4 | ✅ importable now |
| 5 | **Level recurrence** | #4 + level clustering | ❌ build |

---

## 3. Verified decisions

### 3.1 Volume baseline — the round-hour artifact

`spike_recurrence` uses a **strictly trailing** baseline. Where data has a
gap the window straddles dead air, the denominator collapses, and the ratio
explodes. Result: **every round hour reads 15–17/17 at 2.1–4.8×.**

The **cross-day hour-slot** baseline (leave-one-out) produced **zero**
perfect-rate round hours while preserving real activity.

- trailing-30 = **reactive/live** — "is this minute big right now"
- hour-slot = **structural/forecast** — "is this minute big for its hour"

**Never report a trailing-baseline round-hour spike as a market event.**

### 3.2 Population (corrected 2026-09-30)

Eleven tools across 09–10am and 10–11am each carried their own copy of
`2026-07-30 … 2026-08-22`. That range returns **17 dates but the wrong 17** —
it substitutes three overnight-rollover days (zero bars) for 09-01, 09-02 and
09-15. All now use `shared/population.py`. Pinned by
`shared/tests/test_population.py`.

---

## 4. Borrowed-filter semantics — the traps

Reusing a detector does **not** mean reusing its numbers. Each of these has
already produced a wrong answer:

| Trap | Rule |
|---|---|
| **Level hold vs SIDE hold** | "stays within 1pt" and "stays on the far side of the origin" are different questions. The 12:00 success rule is the **SIDE** |
| **Recovery side from the leg, not the touch bar** | a rally passing the origin en route higher touches *through* it; deriving the side from the touch bar silently inverts rallies |
| **Dropped 12:30 turn gate** | a gate reading 0/17 by construction is an artifact, not a finding. Do not reinstate it |
| **`containment`** | absolute-point band, **not day-relative**. Do not call a violent day "undecided" |
| **Consumption denominator** | anchored on the anchor bar's close rather than the leg's true origin, wipe reads 100% on **every** event — arithmetically forced |
| **`E7_WIPE` vs `E7_SECTION_WIPE`** | vs the event's own size vs vs the pre-11:00 level. **Never mix anchors** |
| **Direction-qualified SMC keys** | the engine returns `bos_bullish`, not `bos`. Reading a key it never emits reports a confident zero |
| **`event_phase.py` hardcodes 11:00** | `EVENT_MIN = 660`. Importing it into a 12:00 tool measures 11:00 |
| **30-min features stop at 13:30** | extending them rebuilds a closed section's verified artifact |

---

## 5. What stays section-locked, and why

These are **not** candidates for `shared/`, because each encodes local
vocabulary rather than a general algorithm:

| Kept local | Reason |
|---|---|
| `OPENING_V` (12:00 V + counter-leg) | a shape with its own scale/speed taxonomy |
| `SECTION_REVERSAL` (12:30, 15-min side hold) | a section-specific success rule |
| `CLOSE_1245` | the 12:45 close is its own event family with five distinct questions |
| `MAJOR_MOVES` | a move study, not an anchor detector |

The rule, unchanged: **clock-free algorithm → `shared/`. Window parameters,
fixed windows, thresholds and labels → the owning section.**

---

## Related

| File | Holds |
|---|---|
| `EVENT_INVENTORY.md` | every identifier, window, definition, run command |
| `../README.md` | how to run it |
| `KNOWN_ISSUES.md` | known defects, stated not hidden (sibling doc in `docs/`) |
| `../../docs/SECTION_TEMPLATE.md` | the documentation standard every section follows |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/smc_structure.py` | retired in `c77d549` (2026-11-19) |
| `shared/zigzag.py` | retired in `c77d549` (2026-11-19) |
