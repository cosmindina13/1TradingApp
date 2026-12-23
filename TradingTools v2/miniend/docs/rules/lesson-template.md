# LESSON TEMPLATE — the ONE lesson sheet (prediction-shaped, cross-referenced to the report)

> Status: v2, 2026-12-19 (owner). Replaces the flat 25-column row. The lesson is a *sheet*
> like a prediction block: a few authored text lines + a block of script-filled measurements.
> It is NOT a trade list, and it does NOT repeat the report: the report points at it, it
> points at the report. The values come from the T3 registry
> (`miniend/rules/MEASUREMENT-REGISTRY-v1.csv`) + the 12-stage tracer.

## 0b. What a lesson sheet looks like (the whole story)

```
### L-2026-11-26-03 — FLIP-REFUSAL
**Time:** 07:03 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Prediction #2 · Observation #5 · Trades #3
**Event:** <1-2 sentences: what happened in the market + what the trader did>
**Lesson:** <the one sentence that must be learned from it>
**Rule:** R-ENTRY-02
**Cluster:** FLIP-REFUSAL · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 window | 7-9am | | B3 exhaustion | none |
| A2 tempo | trend-down | | B4 stage | mid-bar |
| A3 location | ? | | C1 intent | follow |
| A4 legs | LH/LL | | C2 position | in-trade(560,15) |
| B1 agreement | diverge | | C3 self | hope |
| B2 volume | 0.9x | | C4 risk | ? |
```

- **Event** — 1-2 sentences: the event + the action taken (authored).
- **Lesson** — ONE sentence: what must be learned (authored). Never a measurement.
- **Rule** — `R-*` ids from `CATALOGUE-3cat-v1.csv` only; `-` if none fits.
- **Cluster** — repeat cluster name (`FLIP-REFUSAL`, `NO-CONFIRM ENTRY`, `EXTREME != TRIGGER`, ...) or `-`;
  `recurrence_count` + `escalation_state` (`open|held|graduated|retired`) sit on the same line.
- **Related** — the report items this lesson belongs to: `Prediction #N`, `Observation N`,
  `Trades #a`, `Block #b` - the same ids the report uses; `-` when none.
- **Facets** (A1-C4) — script-filled from `MEASUREMENT-REGISTRY-v1.csv`; `?` = unknown, never blank.
- **Outcome** — the `| outcome | value |` table is **gone**, including its `| source |` row:
  a lesson is not tied to one trade, and `**Related:**` already names the prediction /
  observation / trades it belongs to. The per-trade MAE/MFE/pnl/exit/duration live in the
  report's Trades section (the report is the numeric authority). A future script can add
  the $ consequence; not essential now.
- **Time** — `HH:MM UTC` is enough to find the trade in the report (UTC literal, no conversion).

## 0d. Facet key — what A1–C4 mean

The 12 cells are **measured** (script, from `MEASUREMENT-REGISTRY-v1.csv`), never authored.
Three families: **A = the setup (where/when we are)**, **B = the tape (what the market is
doing)**, **C = the trader (what you did and how you felt)**.

| cell | name | means | example |
|---|---|---|---|
| **A1** | window | clock ↔ named event: which session slice the event belongs to (`A1.late` = clock ≥ 00:30 UTC) | `7-9am`, `13:00-14:30` |
| **A2** | tempo | last-5-bar character: chop (<30t, alternating) or trend (>30t, 3+ same dir) | `trend-up`, `trend-down`, `mixed` |
| **A3** | location | ticks from VWAP, % position in the session range, key level | `vwap_ticks=26.5;range_pos=28.2%;level=?` |
| **A4** | legs | structure: HH/HL vs LH/LL staircase, 3+ same-direction closes, range expansion | `HH/HL`, `LH/LL`, `mixed` |
| **B1** | agreement | do price / OBV / MFI / delta point the same way? | `agree`, `diverge` |
| **B2** | volume | last bar volume vs 10-bar average (x); climax > 2x | `0.91x`, `1.58x` |
| **B3** | exhaustion | MFI <30 / >70 (a **condition**, not a trigger), climax print, loading tell | `MFI<30`, `MFI>70`, `none` |
| **B4** | stage | where in the entry bar we are + chase distance in ticks | `1-2 follow-through;chase=17t` |
| **C1** | intent | follow / fade / scalp / wait / EXPERIMENT — **manual tag, never scripted** (from the block text) | `follow`, `wait` |
| **C2** | position | in-trade live state: MAE, MFE, duration, exit type | `in-trade(560.0,15.0,530,Close)` |
| **C3** | self | the honest state: `patient`, `hope`, `need-recover`, `revenge`, `tilt` — **manual tag, never scripted** | `hope` |
| **C4** | risk | stop ticks vs swing/ATR, was the target set pre-entry, size | `?` |

Status from the registry: **SOURCED** = `A1.window`, `A1.late`, `C2.position`
(+ the D group: `D.mae_mfe_ratio`, `D.duration`, `D.exit_quality`). Everything else is
**OPEN** — A2, A3, A4, B1–B4 are computed by `measure_facets.py` anyway; **C1, C3, C4 are
declared manual-tag and stay `?`** until someone (or Bonsai reading the block text) fills
them. `?` = unknown, never blank.

## 0c. Two-way cross-reference — no repetition between report and lessons

| In the report (section doc / day doc) | In the lesson sheet |
|---|---|
| `**Lesson:** L-2026-11-26-T03` or `**Lesson:** None` | `**Related:** Prediction #5 · Observation #9 · Trades #3` |
| nothing else about lessons | the whole story lives here |

The report keeps ONE line per block/trade: `**Lesson:** <id|None>`. It never restates the
lesson text, the facets or the outcome — those live here. The lesson sheet never restates the
prediction text / user read — it links to them.

## 0. Who does what on a lesson (same loop as the report half)

| Step | Actor | Tool |
|---|---|---|
| proposal / observation | owner + session transcript (`lessons-<date>.md`) | text |
| run the scripts | main model | `facet_query.py`, `measure_facets`, `commit_lessons` |
| send context to Bonsai | main model | the facet worksheet (T3 values + block text) |
| fill the row (creative slot) | **Bonsai** (`scribe_pro_prompt.md` lesson template, `kind=lesson`) | the fields below |
| verify | main model | count + grep + byte-identical re-run |

## 1. The row schema (columns, in this order)

```
lesson_id, date, time_utc, window, verdict,
block_seq, prediction_ref, observation_ref, trade_ref,
event_desc, lesson_text, rule_ids, cluster,
A1, A2, A3, A4, B1, B2, B3, B4, C1, C2, C3, C4,
outcome, mae_usd, mfe_usd, pnl_usd, exit_type, duration_sec,
recurrence_count, escalation_state, source
```

- `lesson_id` — `L-<date>-T<nn>` (trade row) / `L-<date>-B<nn>` (block row) / `L-<date>-EOD` (day close).
- `date` — `YYYY-MM-DD` (session date, UTC literal).
- `time_utc` — `HH:MM` (trade entry / block lock); `close` on the EOD row.
- `window` — the report's section name (`7-9am`, `9-10am`, … `post-session`).
- `verdict` — `VIOLATED | COMPLIED | CLEAN | UNKNOWN` (EOD: `CLEAN | VIOLATED | MIXED`).
- `block_seq` — the `session_blocks.block_seq` for the claim this row belongs to, or
  `UNLINKED` (a trade not linked to any block — 13 of 40 on 11-26).
- `prediction_ref` / `observation_ref` — the report's numbering; `-` when none.
- `trade_ref` — `[3]` style list of `trade_num` inside `date` (same id space as
  `session_blocks.trade_ids` — never a new key).
- `event_desc` — 1–2 sentences, what happened + what the trader did (authored; EOD: the verbatim quote).
- `lesson_text` — ONE sentence, the authored claim (EOD: the lesson of the day).
- `rule_ids` — `R-ENTRY-02|R-MGMT-04` style, ids from `CATALOGUE-3cat-v1.csv` only.
- `cluster` — the repeat-cluster name (e.g. `FLIP-REFUSAL`), or `-` when no cluster fits.
- `A1..C4` — the facet values from the registry; `=` value, `?` unknown, never blank.
- `outcome` — the measured fact text (`MAE $560.00 / MFE $15.00; pnl -515.16`), never prose;
  numeric `mae_usd, mfe_usd, pnl_usd, exit_type, duration_sec` alongside (EOD: `-`).
- `recurrence_count` — integer, 1 on first sighting.
- `escalation_state` — `open | held | graduated | retired` (EOD: `close`).
- `source` — `trades_render#7` / `predictions_render#3` / `eod_write.py`.

## 1b. The END-OF-DAY entry — same table, same shape

The day-close review is **one more lesson row** (`kind = lesson`, `escalation_state = close`),
so it lands in the same `lessons` table and fits the same upload. `lesson_id` is the
day-level id: `L-2026-11-26-EOD`. `verdict` = the day verdict, `rule_ids` = the rule check,
`lesson_text` = the lesson of the day. The trader's quote is verbatim — it goes in
`event_desc`, never rewritten.

| column | EOD value |
|---|---|
| `lesson_id` | `L-<date>-EOD` |
| `date` | `<date>` |
| `time_utc` | `close` (the day-close clock) |
| `window` | `post-session` |
| `verdict` | `CLEAN | VIOLATED | MIXED` |
| `block_seq` | `-` |
| `prediction_ref` / `observation_ref` | `-` |
| `trade_ref` | `-` |
| `event_desc` | **the trader's quote, verbatim** (`review_verbatim`) |
| `lesson_text` | the ONE-sentence lesson of the day |
| `rule_ids` | the day's rule check (`R-...|R-...`) |
| `cluster` | `-` |
| `A1..C4` | `?` (day grain — no per-bar facets) |
| `outcome` | `net <day_net> on <n_trades> trades · blocks <n_blocks> · verdicts <C>/<V>/<U>` |
| `mae_usd..duration_sec` | `-` |
| `recurrence_count` | `1` |
| `escalation_state` | `close` |
| `source` | `eod_write.py` |

### 1b.1 The rendered block (what the lesson file prints at day close)

```
## END OF DAY — trader's own review

**Review (verbatim):** "<the trader's own words, exactly as recorded>"

**Session facts:** net {day_net} on {n_trades} trades · blocks {n_blocks} ·
verdicts {COMPLIED}/{VIOLATED}/{UNKNOWN} · lessons {n_lessons}

**Rule check:** {the day's rule ids from the catalogue} 

**Lesson of the day:** <ONE sentence — Bonsai-authored, optional; `-` if none>

**Verdict:** {CLEAN | VIOLATED | MIXED}
```

Field rules (hard):
- **Review (verbatim)** — the quote only; a `[derived: …]` note may follow, the quote is
  never edited. Empty: `NULL — no end-of-day review recorded`.
- **Session facts** — script-only, from `trades` / `session_blocks` / `INSTANCE-TABLE-v1.csv`;
  must agree with the report's arithmetic check (difference exactly 0.00).
- **Rule check** — `R-*` ids from `CATALOGUE-3cat-v1.csv` only; `-` when none.
- **Lesson of the day** — ONE sentence, no `$`.
- **Verdict** — derived from the rule check.
- Source quote: `miniend/rules/lessons-<date>.md` line
  `- END OF DAY — trader's own review: "…"` (never parsed, never paraphrased).
- Regenerated by `scripts/core/eod_write.py` → `EOD-<date>.csv`, `LESSON-EOD-<date>.csv`, `eod.md`.

The `EOD-<date>.csv` file (`eod_write.py`) is the human-readable rendering of this row;
the row itself is this table. Rules from `end-of-day-template.md` §3 still apply
(quote verbatim, facts script-only, rule ids from the catalogue, verdict derived).

## 2. The Markdown line a filled row renders to (what Bonsai writes)

```
- {{lesson_text}} — rule {{rule_ids}} · {{verdict}} · {{date}} · ref {{trade_ref}} · T4: {{lesson_id}}
```

## 3. Example row (2026-11-26, measured values)

```
L-2026-11-26-01, 2026-11-26, UNLINKED, [3], FLIP-REFUSAL, lesson_candidate,
R-ENTRY-02|R-MGMT-04, "Don't long into a descent on a vibe: #3 longed into a 25.5-pt drop",
A1=9-10am, A2=trend-down, A3=?, A4=LH/LL, B1=diverge(P up, OBV/MFI down), B2=?, B3=?, B4=mid-bar,
C1=follow, C2=in-trade(560,15), C3=hope, C4=?, outcome=MAE $560 / MFE $15, VIOLATED, 1, open,
lessons-2026-11-26.md
```

## 4. The `kind` ladder (promotion is a gate, never automatic)

`observation → feedback → lesson_candidate (OPEN, tally 1+) → lesson (learned | improved-on |
drill-next) → rule (moves LAST)`.

- `lesson_candidate → lesson` requires **3 clean instances across dates** (D2, stamped
  2026-12-19); TEMP rules keep the 2-session bar.
- A `verdict = CLEAN` row is a clean instance; `VIOLATED` is evidence, not promotion.
- `structural proposal` (format ideas) is a side channel into `TEMPLATES.md`, never a lesson.

## 5. Where the data lives

| Item | Path |
|---|---|
| lesson rows (CSV, this schema) | `miniend/rules/LESSONS-TABLE-v1.csv` → `perf.db.lessons` |
| T4 instance rows (one per trade) | `miniend/rules/INSTANCE-TABLE-v1.csv` |
| facet definitions | `miniend/rules/MEASUREMENT-REGISTRY-v1.csv` |
| rule cards (T1) | `miniend/rules/CATALOGUE-3cat-v1.csv` |
| seed narrative (never parsed) | `miniend/rules/lessons-<date>.md` |
| the live template Bonsai fills | `scripts/live/scribe/scribe_pro_prompt.md` `## lesson` |
