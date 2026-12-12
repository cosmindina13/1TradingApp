# 2026-11-26 NQ — EU Session (07:00–11:30 UTC)  [START-TEMPLATE PROTOTYPE]

> **Market:** NQ Pre-London / London Open / Post-London
> **Session folder is ISOLATED:** rules/doctrines inherited, NO records (trades/CSV/P&L) copied.
> **Intent:** {{session intent — trading / data-gathering experiment}}

---

## 🦝 Pre-Session

- **Overnight range:** 25,027.00 – 26,170.25 (1,143.25 ticks; midpoint 25,598.62)
- **Price at startup:** 26,409.75 at {{HH:MM:SS}} (811 ticks above overnight midpoint)
- **VWAP at open:** 26,403.31
- **Yesterday H/L:** {{prior-day high / low}}
- **Last 30-min range:** {{range @ startup}}
- **Key levels:** {{prior-day / overnight extremes — recipe OPEN, see triage #8}}
- **Sentiment (stored, news_sentiment.duckdb):** divergence 0.8754 — AI 0.90 / crowd 0.6154 / news 0.0246; Danelfin aiscore 7, TipRanks VeryNegative, StockTwits bullish_pct 0.6154. *AI-bullish vs news-flat/contrarian split.*

## 📅 Session Phase Schedule (UTC)

| Window | Doctrine |
|---|---|
| 07:00–08:00 Pre-London | Range-fade only, tight stops (5–8 ticks) |
| 08:00–08:15 London Open | Regime change — wait 08:00–08:05 confirmation |
| {{event windows generated from section events, ≤14:30, major/custom only}} | {{doctrine per event}} |

> Prototype note: rows above are 11-26's actual schedule for visual comparison.
> In v2 this table is GENERATED from `scripts/sections/*/event_data` (no overlaps — see triage #9).

---

## 🎯 Predictions

### Prediction #1 — {{HH:MM}} UTC ({{window}})

Status: ⏸️ OBSERVING
Prediction (≤15 words): "{{...}}"
Risk plan: Trigger {{...}} · Stop {{...}} · Target {{...}} · Max loss {{...}} · Hard cutoff {{...}}
Scenario: A {{trigger → action}} · B {{trigger → action}} · C {{trigger → action}}
Rules checked: {{✅/⚠️/❌ per rule actually used}}
Outcome: {{PENDING — scored at end prep: ✅ CONFIRMED / ⚠️ PARTIAL / ❌ WRONG + 2h look-ahead}}

### 🕕 {{HH:MM}} UTC — Observation logged (NO prediction committed)

**Window:** {{window — falls back to main sections 7–9am / 9–10am when unknown}}
**Lock:** {{HH:MM}} UTC
**Source:** {{tape read / CSV / user note — never empty}}

**User's read:**
"{{verbatim}}"

**Locked read:**
{{script-verified bars/levels at lock}}

**Interpretation:**
{{judgement — [subjective-unproven] belongs HERE only}}

### 🕕 {{HH:MM–HH:MM}} UTC — Observation logged (multi-trade feedback)

**Window:** {{window}}
**Lock:** {{07:07–07:13 (6 trades) — trade-ids #4–#9}}
**Source:** {{...}}

**User's read:**
"{{verbatim group feedback}}"

**Locked read:**
{{per-trade facts for the locked range — script-supplied}}

**Interpretation:**
{{group judgement}}

---

## 📊 Trades

<!-- Script-filled at import (21-col row: # · Dir · Entry→Exit · Times · Qty ·
     Ticks · P&L · Exit · MAE · MFE · ETD · Grade · Rules · Notes).
     NEVER hand-typed, NEVER Bonsai-formatted. Empty at session start. -->

| # | Dir | Entry → Exit | Time | Qty | Ticks | P&L | Exit | MAE | MFE | ETD | Grade | Rules | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

---

## 📦 Session Summary

| Metric | Value |
|---|---|
| **Trades committed** | {{0 at start}} |
| **P&L** | {{—}} |
| **Win rate** | {{—}} |
| **Predictions recorded** | {{0 — scored at end prep}} |
| **Avg capture rate** | {{computed at end prep}} |

## 📦 Lessons — 2026-11-26

<!-- End-of-session only. Kinds: learned · improved-on (repeat rule by region) · drill-next.
     Carried-forward rules from earlier sessions land HERE via DB, never as copied text. -->

- {{lesson}}

---
---

# TRIAGE — in 11-26 but NOT necessary in v2 (argue with each cut)

| # | 11-26 item | Verdict | Why |
|---|---|---|---|
| 1 | `🔍 REVIEW DUE — handoff #6` above the H1 title | **DROP** | Scribe artifact bug; review markers live inside fragments, renderer never places them above the title |
| 2 | `Regime: Trending (ADX 25.50)` | **DROP** (your ruling) | Startup noise; ADX may stay a DB context column, not report text |
| 3 | `Round numbers: 26,200 / 26,300 / 26,500 / 26,600` | **DROP** | Round-number levels banned; duplicated the key-levels line anyway |
| 4 | `Bars verified: 859 × 1min, 3,382 × 15sec…` | **DROP** | Data-loading telemetry, not session content; belongs in reconciliation if needed |
| 5 | `NT chart read (15sec): … RSI 79, VWMA…` paragraph | **DROP as template field** | Vision output, not script-derivable; keep only as optional manual annotation slot |
| 6 | `## 📜 Carried-forward rules` — 8 rule texts copied from 11-25 | **DROP from template** | Your ruling: rules → DB + Lessons, not passed day-to-day as text; at most a pointer count |
| 7 | Header blockquote `Rule principle: Pre-London = range-fade only…` | **DROP** | Duplicates the Phase Schedule doctrine column; one home for doctrine |
| 8 | `Key levels: Support 26,300 / Resistance 26,500` as stated | **REPLACE** | Source FOUND: `session_startup.py:146-154` computes nearest ±100/200 round numbers (26,300/26,500) — the banned recipe itself; v2 uses defined prior-day/overnight extremes once recipe is frozen |
| 9 | Phase schedule overlaps (09:30–13:30 Digestion contains 12:00 + 12:30 rows) | **REPLACE** | Hand-written overlap; v2 generates non-overlapping windows from section events ≤14:30 |
| 10 | `[subjective-unproven]` tagged on nearly every block | **RESTRICT** | Prompt artifact; tag belongs only on judgement fields (Locked read/Interpretation), not facts — facts are script-verified |
| 11 | Empty placeholder observations (`User's read: "N/A"`, repeated `POST-SESSION` blocks) | **REJECT at validation** | Builder refuses empty Window/Lock/Source; unmatched text lands in `unclassified_blocks`, never as fake observations |
| 12 | Duplicate `Prediction #1` + `#2` both headed 06:55 (body locks 06:48) | **PREVENT** | Numbering derived from Lock time by the builder; heading/body mismatch impossible |
| 13 | 6-column trade table, 4 P&L cell formats (`+$x`, `$x`, `($x)`) | **REPLACE** | Script-filled 21-col row, one canonical money format (`clean_money`); Bonsai never formats trades |
| 14 | Session Summary without capture rate / drill-next | **EXTEND** (handled in template) | FORMAT_FILTER imports: avg capture rate, What I Did Right, Rules to drill next — added above |
| 15 | `template_11_25_session.md` (in the 11‑26 folder) | **ANCESTOR REFERENCE — not a live template** | How it got there: copied 2026‑12‑07 19:14 from `testing_trading-11_25/` with the patterns file as the starter kit (HANDOFF:61 "Copied templates from 11-25 folder"; byte‑identical to 11‑25 original; whole folder git‑untracked). Its 4‑doc skeleton (session log → trade analysis → signs missed → lessons, prediction ≤10 words, ⏳ PENDING) is superseded by the T1/T2/T3 union — contributed prediction/outcome fields, then retired to `templates/` history |
| 16 | `template_NQ_EU_patterns.md` (367 lines) | **NOT a session template — pattern catalogue** | Same Dec‑7 copy event, byte‑identical. **Copy chain (measured):** original `Trading sessons/2026-08-10_NQ_EU_patterns.md` (last edited 2026‑09‑10, aggregates computed 2026‑09‑06 via `pre_london_scanner_v3.py --aggregate`) → copied 2026‑12‑02 into `testing_trading-11_25/` renamed `template_…` → copied again 2026‑12‑07 into `testing_trading-11_26/` (all sha256 `4b4bffd9…`). Identical because it is a **frozen September snapshot** carried as kit reference — nobody appended Nov events (Nov patterns were logged inside session docs/lessons instead). Content is a cross‑day Pre‑London liquidity‑trap log (phases A–D buildup/tag/sell/trough, ticks/% schema, no absolute prices). v2 home: schema → `rules/analysis/` pattern‑log reference; per‑session entries → `processed/findings/`; the day report carries only pattern tags / signs‑missed refs **Data-point verdict (2026-12-10): nothing new — superseded by 07-09am_open (pre-London scanner + opening_shape/start_of_hour findings recompute the same points); frozen Sept reference only.** |
| 17 | `pattern_0915_0922.note.md` | **NOT a template — Tier‑0 input note** | Trigger: post‑session scribe `--inbox` note (2026‑12‑08 03:19, frontmatter `kind: decision_log, mode: POST-SESSION`) carrying the trader's 09:15–09:22 leg‑up→leg‑down observation for Bonsai to file. Copied to `raw/incoming/2026-11-26/`; its filed output is an observation fragment, and its lesson stays OPEN ("needs another date to graduate") in the measurement tracker |
| 18 | `template_NQ_EU_session.md` (absent from v1 11‑26 folder today) | **This IS the T3 origin** | Preserved in v2 copies (`data/raw/sessions-11_26/`, `scripts/pipeline/testing_trading-11_26/`); v1 original survives in `testing_trading-11_25/`. Paths in TEMPLATES.md corrected accordingly |

Raw tier for this prototype copy: the 3 Grid CSVs (6+21+14 rows, Dec 7/8 exports)
were copied — not cut — to `TradingTools v2/miniend/raw/incoming/2026-11-26/`.
v1 originals untouched.
