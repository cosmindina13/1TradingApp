# SECTION STATUS — `12-1pm_open` (restructure in progress)

> **HISTORICAL — audited 2026-11-22.** This file predates the current build.
> Live state: `section.meta.json`, `run_section.py --check`, `git log`. Do not
> resume work from this file without re-measuring.

**Section:** 12:00–13:00 UTC, NQ, replaydata.duckdb / bars_1min
**Population:** 17 usable of 20 candidates (07-31, 08-05, 08-11 rollover days excluded)
**Entrypoint:** `run_section.py` (only command — `--check`, `--date`, `--only`, `--reports-only`)
**Storage contract:** `reports/*.json` is the authority; Markdown is generated, never hand-edited

---

## Migration progress (per docs/PHASE1_TOOL_VERDICTS.md §6d ordered steps)

| # | Step | Verdict | Status | Details |
|---|------|---------|--------|---------|
| 0 | Baseline fp fingerprints | — | ✅ DONE | git HEAD: e6d7eae; FP events.json: 361cd8c6c45dbf1d; FP major_moves.json: 1092d319ef37cc60; sha256 events.md: 9eea3431…; sha256 moves.md: 2a0a6f6e…; --check exit 0; pytest 10/10 pass (superseded - now 11 section tests) |
| 1 | Make `--check` real | V3 items 1+3 | ✅ DONE | `run_section.py` now validates population (17 sessions), per-date measurements, fails on COVERAGE-only/empty payloads |
| 2 | CLI + date routing | V1 item 1, V2 item 5, V3 item 2 | ✅ DONE | `run_section.py` 314 lines; `--date`/`--only`/`--reports-only`/`--check` defined at lines 281–284; a dated run forwards `--date` to each stage (line 110) |
| 3 | V2 ABSORB `run_major_moves.py` | ABSORB | ✅ DONE | `retrace()` swap from `shared/smc_events`, coverage gates, denominator decision; per-date `major` count shifts: **NONE** |
| 4 | V1 MODERNISE `run_events.py` | MODERNISE | ✅ DONE | `pipelines/run_events.py` 423 lines; markdown half lives in `renderers/render_events.py` (`from renderers.render_events import render_markdown`, line 58) |
| 5 | Split renderers + move old folders | Structure | ✅ DONE | `renderers/render_events.py` 430 lines + `renderers/render_major_moves.py` 294 lines; old folders at `archive/.retired/event_1200_events` and `archive/.retired/event_1200_major_moves` |
| 6 | Docs pass | Structure | ✅ DONE | `docs/KNOWN_ISSUES.md` exists; root `KNOWN_ISSUES.md` gone (`ls` → No such file or directory) |

---

## Current file layout vs target

**Current (on disk):**
```
12-1pm_open/
├── run_section.py              (314 lines — --check / --date / --only / --reports-only)
├── README.md
├── STATUS.md
├── Events_i_see.md             (authoritative)
├── FUTURE_UPDATES.md
├── 12-1pm_events.md            (GENERATED)
├── 12-1pm_moves.md             (GENERATED)
├── Report  summery and notes 12-1pm.md  (stray user notes — not part of section)
├── docs/
│   ├── EVENT_INVENTORY.md
│   ├── FEATURE_MATRIX.md
│   ├── KNOWN_ISSUES.md         (moved here from root)
│   ├── PHASE0_LOCAL_TOOL_AUDIT.md
│   ├── PHASE1_TOOL_VERDICTS.md
│   └── SECTION_HANDOFF.md
├── pipelines/                  (measurement)
│   ├── run_events.py           (423 lines; imports renderers.render_events)
│   └── run_major_moves.py      (360 lines)
├── renderers/                  (markdown halves)
│   ├── render_events.py        (430 lines)
│   └── render_major_moves.py   (294 lines)
├── tests/
│   └── test_events.py          (11 tests)
├── reports/                    (AUTHORITY — paths must not move)
│   ├── event_1200_events.json
│   └── event_1200_major_moves.json
└── archive/
    └── .retired/
        ├── event_1200_events/          (old folder; nested tests/ now empty)
        └── event_1200_major_moves/     (old folder)
```

**Target layout (from PHASE1_TOOL_VERDICTS.md §6b):**
```
12-1pm_open/
├── run_section.py
├── README.md                   (+ storage-contract sentence)
├── Events_i_see.md
├── FUTURE_UPDATES.md
├── 12-1pm_events.md            (GENERATED)
├── 12-1pm_moves.md             (GENERATED)
├── docs/
│   ├── EVENT_INVENTORY.md
│   ├── FEATURE_MATRIX.md
│   ├── SECTION_HANDOFF.md
│   ├── KNOWN_ISSUES.md         (moved from root)
│   ├── PHASE0_LOCAL_TOOL_AUDIT.md
│   └── PHASE1_TOOL_VERDICTS.md
├── pipelines/
│   ├── run_events.py           (modernised)
│   └── run_major_moves.py      (ABSORB done)
├── renderers/
│   ├── render_events.py        (NEW)
│   └── render_major_moves.py   (NEW)
├── tests/
│   └── test_events.py          (moved from event_1200_events/tests/)
├── reports/                    (AUTHORITY — paths must not move)
│   ├── event_1200_events.json
│   └── event_1200_major_moves.json
└── findings/                   (only if D1 spike report approved — NOT approved yet)
```

**Deliberately absent:** `chart/` (no chart), `event_data/normalized/` (only 09-10am earns that layout), second runner.

---

## What the workers completed before free-tier cutoff

- **Step 1:** `run_section.py --check` now fails properly — validates `population` field, 17 date keys, per-date measurement records, rejects COVERAGE-only payloads. Previously dead code (stem-inference never matched) is replaced with `_check_evidence()`.
- **Step 3:** `run_major_moves.py` absorbed `shared/smc_events.retrace()`, added coverage gates (`min section-bars`, `FLAT_SECTION`), one denominator decision. Parity verified: per-date `major` count shifts = NONE.
- Docs: pointer repairs on `KNOWN_ISSUES.md`, `README.md`, `EVENT_INVENTORY.md`, `FEATURE_MATRIX.md`.

## Verification commands (run these after each worker session)

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
cd "E:/1TradingApp/TradingTools/miniend/scripts/12-1pm_open"

# 1. Check passes on clean tree
"$V" run_section.py --check                               # expect exit 0

# 2. Observe --check failing on drift (restore from git after each)
#    (a) delete a JSON → expect exit 2, then git checkout
#    (b) cut JSON to one date → expect exit 2
#    (c) touch a .md to be older than its JSON → expect exit 2

# 3. Dated run writes only to dated path, section artifacts fp-identical
"$V" run_section.py --date 2026-08-18

# 4. Full rebuild reproduces step-0 fingerprints
"$V" run_section.py

# 5. Tests pass
pytest tests -q

# 6. No unintended Python changes outside 12-1pm_open
git status --porcelain -- 'TradingTools/miniend/scripts/12-1pm_open/*.py'
```

## Forbidden (do not touch)

- `shared/` — any module (population, returns, smc_events, consumption, spike_builder, spike_recurrence)
- `opencode.json`, `opencode files/`, `.opencode/team/*.md` — opencode config is off-limits
- Any other section (`07-09am_open`, `09-10am_open`, `10-11am_open`, `11-12am_open`)
- Thresholds, windows, clocks, `HOLD_MIN=15`, or any published number
- `reports/event_1200_events.json` / `reports/event_1200_major_moves.json` paths — authority, must not move
- Stale docs: `PHASE0_LOCAL_TOOL_AUDIT.md` was restored to HEAD this phase, do not re-rewrite

## Spike report (D1) — NOT approved

Do not create `pipelines/spike_measurements.py`, `renderers/render_spike_measurements.py`, `findings/`, or spike tests. The build (~800 copied lines) only happens if D1 is explicitly approved. Add KI-7 to `KNOWN_ISSUES` only after step 6 is done.

---

## Next actions

All of steps 2 / 4 / 5 / 6 are **DONE** (see the table above). What remains is not
step work; it lives in the register:

| open item | where |
|---|---|
| **4.1 report template** — the user's stated main remaining work | `FUTURE_UPDATES.md` §4.1 |
| 4.4 result contract, 4.5 PENDING manifest, 4.6 `analyse()` early return, 4.7 promote the 40%/60% rule | §4.4-4.7 |
| 2.1 / 2.3 / 3.1 — cannot be closed historically, need live sessions | §2.1, §2.3, §3.1 |
| 1-2:30pm — after 09-10 -> 10-11 -> 11-12 -> 12-1 are tested live | §5 |
