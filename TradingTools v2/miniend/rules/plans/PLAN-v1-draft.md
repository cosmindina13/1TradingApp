# Plan: Rules → Lessons → Report Signal Loop (2026‑11‑26)

> **Status:** DRAFT — awaiting your verification before committing to build.
> **Date built:** 2026‑12‑18
> **Owner:** Trash Panda Trader (miniend persona)
> **Convention:** All paths under `E:/1TradingApp/TradingTools v2/miniend/trading_sessions/2026-11-26/`.
> **Memory #15:** Trade questions answered ONLY from `perf.db`, `historicaldata.duckdb`, `replaydata.duckdb` via the **miniend** skill — never Desktop/OldTradingData or NinjaTrader Data folders.

---

## 1. Goals

1. Organise trading rules into a **template covering ≥90 % of the current rules**.
2. Add **clar markers** for repeat mistakes (time ranges, locations, event-specific).
3. Build **scripts that measure those markers** so a quick reply exists once all rules finish in the DB.
4. Expand the metric library so future sessions can spot new patterns and cite them in reports.
5. Create the **full loop**: Rule → Lesson → Observation → Prediction → Report → DB fact.
6. Upload key findings to the holographic **fact_store**.

---

## 2. Inventory (what already exists)

| Artifact | Path | Role |
|---|---|---|
| Faceted rules index | `rules/CATALOGUE-3cat-v1.md` (+ csv) | 58 rule IDs, primary/category/facet, 112 cross-refs |
| Lesson/feedback catalogue | `rules/LESSONS-FEEDBACK-LIST-v1.md` | 112 items L001–L112, type/source |
| Coverage audit | `rules/COVERAGE-AUDIT-v1.md` | Shows covered vs missing (T3 MEASUREMENT, T4 INSTANCE) |
| Raw trades | `trades_render.md` | 40 trades, #/entry/exit/dir/ticks/p&l/etc. |
| Session flatten | `archive/2026-11-26_NQ_day.md` | Predictions, linked trades, net P&L (+$3518.60) |
| Predictions render | `predictions_render.md` | Per-prediction blocks (time, status, read, interp, linked trades, facts) |
| Sections (EU windows) | `sections/2026-11-26_EU_*.md` | Pre/London/event windows |
| Archive day log | `archive/2026-11-26_NQ_day.md` | Session facts, net totals |
| Random notes (your ask) | `rules/random_notes.md` | Restatement of goals — needs structuring |

**Path convention (memory #15):** `E:/1TradingApp/TradingTools v2/miniend/...` only. Never touch `Desktop\OldTradingData` or `NinjaTrader Data`.

**Tooling preference (memory #110):** prefer **opencode free workers** (`oc-team.sh` / `opencode run`, cost $0); global authority = `worker-route` skill. Local Bonsai via delegate_t if multi-file project work.

**Python venv:** `.venv/Scripts/python.exe` (NOT C:/Python314). Memory #238.

---

## 3. Uniform Template Design

### 3.1 Signal card row (one line per prediction block)

```csv
PredId,Window,Status,Time,LockedRead,UserRead,Interpretation,LinkedTrades(#,Entry,Exit,Dir,Ticks,P&L,Pot2m_ticks,Pot2m_,MaxAdv2m,ExitQual,Ref,MatchedLessonIds,Category,SignalText
NQ#2,06:48-07:09,OBSERVATION,"06:57:18","06:59:38",Short,43,+209.84,24,120.00,565.00,just_right,2026-11-26_NQ#1,2026-11-26_NQ#2,L036,L044,L047,L091,A-TERRAIN,B-B,C-D-E,"Observation logged; no commit"
```

Fields:
- **PredId** – NQ#N from `predictions_render.md`
- **Window** – 7-9am / London / post-session
- **Status** – OBSERVATION / CONFIRMED / WRONG / PENDING
- **Time** – locked read timestamp
- **LockedRead / UserRead** – raw text
- **Interpretation** – subjective-unproven / confirmed / wrong
- **LinkedTrades** – comma-separated rows from `trades_render.md` (entry/exit/dir/ticks/p&l...)
- **MatchedLessonIds** – IDs found in `LESSONS-FEEDBACK-LIST-v1.md` (e.g. L062 = first stop=accept flip)
- **Category** – A/B/C/D/E from 3cat catalogue
- **SignalText** – short match summary

**Target file:** `trading_sessions/2026-11-26/predictions_signal_sheet.csv` (~150 lines even for 25 predictions).

### 3.2 Marker taxonomy (common markers connecting rules ↔ lessons ↔ observations)

#### A. Terrain (Where am I?)
| Metric | Definition | Measure inside lesson | Where in report |
|---|---|---|---|
| A1 window | UTC clock vs named events (07 pre-London, 08 London, 09 Euro, 09:19/09:50, 12:00…) | L860–L899 (Section 5) | Prediction "Window" column |
| A2 tempo | Last-5 bars: same-dir count + avg range ticks (chop <30t vs 3+same-dir >30t) | L020–L023 (TEMP rules) | Prediction "Scenario analysis" |
| A3 location | Near support/resistance/wave/VWAP side / range edge/mid/top/bottom / pre/London dip | L025–L030 (A3) | Prediction "Key levels" |
| A4 legs | HH/HL staircase, 3+ same-dir closes, range contraction/expansion | L032–L035 (A4) | Prediction "Direction-call rate" |

#### B. Evidence / Tape (What proves right now?)
| Metric | Definition | Measure inside lesson | Where in report |
|---|---|---|---|
| B1 agreement | Price × OBV × MFI all moving same direction (divergence = seller-accumulation) | L040 (OBV/MFI agreement) · L044 (leading tell) | Prediction "Scenario C: OBV+MFI diverge stand aside" |
| B2 volume conviction | Last-5 avg vol vs 10-bar avg; 6 red bars; peak vol 18,426 | L041 (vol spike) · L046 (chop phase vol) | Prediction "Chop phase outcome" |
| B3 exhaustion | MFI extreme (<30 or >70 alone) = condition, not trigger | L051–L054 (OBV-MFI extremes) | Prediction "#3 V-recovery long FAILED" |
| B4 confirmation stage | Mid-bar closed / follow-through bars / stabilization 1–3 bars post-capitulation | L054 (manual close bleed) · L055 (target before entry) | Prediction "Linked trades exit qualifiers" |

#### C. Position / Risk (Am I doing this to myself?)
| Metric | Definition | Measure inside lesson | Where in report |
|---|---|---|---|
| C1 intent | Follow / fade / scalp / wait / experiment (deliberate) | L061 (DELIBERATE EXPERIMENT) · L082 (bias flip edge) | Prediction "User read: vibes/data-gathering" verdict |
| C2 position state | Flat / in-trade (MAE/MFE ratio) / Target hit / Stop placement / Scale-out | L070 (MAE/MFE diagnostic) · L073 (exit rationale) | Prediction "Net P&L" |
| C3 self-state | Patience / hope / revenge / need-to-recover / tilt | L063 (need-to-recover size zero) · L067 (experiment tag) | Prediction "Deliberate experiment" verdict |
| C4 risk shape | Stop at swing? section-bar range? target set pre-entry? | L075–L081 (stop placement, target logic) | Prediction "Exit Qual" |

#### D. Metrics to measure (future learning)
- MAE vs MFE ratio (grid MAE/MFE table, L316–L322)
- OBV delta (net change between entry/exit)
- MFI swing (current − prior session MFI)
- Volatility: last-5 avg vol, 6 red bars, peak vol, round high/low
- Tick count / range expansion (bars, ticks, advance ticks)
- Direction-call rate (% bars matching expected trend)
- Delta trend (price direction vs MFI/OBV)
- Range top/bottom entry (pre/London dip)

Pattern fingerprints (repeat across sessions):
- Three consecutive same-direction stops → STOP TRIGGER (L143–147)
- Three consecutive fades → FADE TRIGGER (L146–149)
- Alternating 3+ bars, range <30t avg → CHOP (L115–117)
- Expanding range + 3+ same-dir bars → TEMPO SHIFT (L114–118)
- High MFI (>70) on bullish day → Condition ≠ trigger (L024–L026)

---

## 4. Script Blueprint (files & logic)

### 4.1 Files to create

```
scripts/
├── extract_predictions_signals.py   ← main engine
├── build_signal_cards.py            ← writes pred_signal_sheet.csv
└── pattern_report.py                ← aggregates by pattern → sessions_pattern_report.md
```

### 4.2 Core pipeline (per session)

```
for session in [2026-11-26]:
    load trades_render.csv          # from trades_render.md
    parse predictions_render.md     # blocks: time, status, linked trades, facts
    parse archive NQ_day.md         # net P&L per block
    load lessons LESSONS-FEEDBACK-LIST-v1.md → map ID → type/source
    load catalogue CATALOGUE-3cat-v1.csv → primary/categories/facets
    compute per trade: dir, ticks, p&l, pot2m_ticks_$, maxadv2m, exit_qual
    compute per block: net_pnl, #trades, win_rate, best_window, worst_window,
                     maef_mfe_ratio, obv_delta, mfi_swing, vol_stats, tick_count, range,
                     direction_call_rate, delta_trend
    join matched_lesson_ids from text for R-ENTRY-xx, R-LIQ-xx, R-MGMT-xx
    category = primary from catalogue
    signal_text = f"{outcome} | {matched_lesson_ids} | {category}"
    append row to pred_signal_sheet.csv
write pattern_report.md: group identical (window, dir, leg, maef_mfe, obv_delta, vol_spike, tick_count, range)
```

### 4.3 DB upload (holographic fact_store)

After each run, insert key findings as facts:

```json
{
 "fact_id": 136,
 "content": "During 2026-11-26 chop phase (08:18-08:34): direction-call rate mostly wrong; large losses cut before becoming disasters; first clean read out 08:33:26.",
 "valid_from": "2026-11-26",
 "keywords": ["chop","anticipation","maef_mfe","volume_climax_low"],
 "origin": "derived",
 "category": "tool",
 "tags": "chop,timing,risk"
}
```

Use `fact_feedback(action="helpful")` after confirming accuracy.

---

## 5. Phase Timeline

| Phase | Tasks | Target |
|---|---|---|
| **Phase 1** (this week) | Draft `predictions_signal_sheet.csv` skeleton + `extract_predictions_signals.py` stub; run on 2026-11-26 data; verify 25 rows. | ✅ |
| **Phase 2** | Populate remaining predictions (NQ#3–#36+, legacy 07-28/07-29/08-03 US); integrate duckdb queries. | End of week |
| **Phase 3** | Auto-generate `sessions_pattern_report.md`; validate against known outcomes (chop anticipation cost $445). | Week 2 |
| **Phase 4** | Review & promote stable groups to `CATALOGUE-3cat-v1.csv`; mark `U*` rows as DOCTRINE/INSTANCE. | Week 3 |
| **Phase 5** | Upload key findings to DB (`fact_store`), mark helpful via `fact_feedback`. | Week 3 |

---

## 6. Approvals / Constraints (before building)

- [ ] Path convention: `E:/1TradingApp/TradingTools v2/miniend/trading_sessions/2026-11-26/` only.
- [ ] Use **opencode free workers** (`oc-team.sh` / `opencode run`, cost $0); global authority = `worker-route` skill. Local Bonsai via delegate_t if multi-file project work.
- [ ] Python venv: `.venv/Scripts/python.exe` (NOT C:/Python314). Memory #238.
- [ ] Do NOT modify `Desktop\OldTradingData` or `NinjaTrader Data` folders. Memory #15.
- [ ] Skill consolidation: `.hermes/skills` is canonical store (9 skills); `.agents/skills` junction removed (#184).
- [ ] Tooling rename `tooling/ → scripts/`, `tooling/windows/ → scripts/sections/` already reflected in code/docs/tests/PRODUCTION plans; MANIFEST bytes/sha256 recomputed (#247).

---

## 7. Deliverables Checklist

| # | File | Purpose |
|---|---|---|
| 1 | `rules/CATALOGUE-3cat-v1.csv` | faceted rules (done) |
| 2 | `rules/LESSONS-FEEDBACK-LIST-v1.md` | 112 items (done) |
| 3 | `rules/COVERAGE-AUDIT-v1.md` | coverage gaps (done) |
| 4 | `trades_render.md` | raw trade table (source) |
| 5 | `archive/2026-11-26_NQ_day.md` | session facts (source) |
| 6 | `predictions_render.md` | prediction blocks (source) |
| 7 | **`trading_sessions/2026-11-26/predictions_signal_sheet.csv`** *(new)* | compact signal cards (to be generated by script) |
| 8 | **`scripts/extract_predictions_signals.py`** *(new)* | extraction engine (template) |
| 9 | **`scripts/build_signal_cards.py`** *(new)* | writes CSV |
| 10 | **`scripts/pattern_report.py`** *(new)* | aggregates patterns → `sessions_pattern_report.md` |
| 11 | `trading_sessions/2026-11-26/predictions_render_signal.md` *(new)* | human-readable signal view |
| 12 | DB facts via `fact_store` (key findings, e.g. "chop anticipation bad") *(new)* |

---

## 8. Risks & Mitigations

- Missing future sessions → keep `feedback-legacy-sessions.md`, `lessons-*.md`, `predictions_render.md` as fallback evidence. Tag unresolved as `OPEN`.
- Subjective reads → label `[subjective-unproven]`; let measurement disprove (rule of record L042). Delete unproven ≠ wrong.
- Large datasets → process in chunks; avoid full scans; use duckdb batch mode.
- Metric drift (e.g. MFI threshold 30 changed) → version each finding with `valid_from`; update when confirmed.

---

## 9. Immediate Action (next step)

Run the skeleton generator on **2026-11-26** data to produce the first 25 rows of `predictions_signal_sheet.csv`:

```bash
python3 scripts/extract_predictions_signals.py --session 2026-11-26
```

Then review and fill in the rest. Confirm output matches `trades_render.md` totals (+$3518.60).

---

## 10. Open Items for Your Decision

1. **Promotion bar**: OBV 3 examples vs TEMP 2 sessions — pick one.
2. **R-MISTAKE-04 ">20:30 ET"** vs project's **UTC-literal times** — needs an owner ruling before coding (flagged, not silently converted).
3. **Round-number levels**: overnight-only (LIQ-05 note, 2026-12-10) — kept as optional A3.
4. **Add OBV/MFI/Delta measurements** as T3/T4 (scripted-determinism layer).
5. **Open candidates**: U9/U14/U15 stay OPEN until proven; cells exist, actions unproven.

---

*End of plan — ready for your review and adjustments.*
