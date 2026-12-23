# Session Report Template — FROZEN (gate P3.3 / S1-G6)

> Frozen at gate **P3.3** (2026-12-09 UTC). Derived from `S2_FINAL.md` §3 — the 8-section
> skeleton with canonical IDs and loss-first render order.
> Render target: `miniend/reports/YYYY-MM-DD_NQ.md`.
> **Numbers below are canonical section IDs, not render positions.**

**Render order (loss-first, frozen):** `1 → 5 → 6 → 7 → 4 → 3 → 2 → 8`

**Reading-surface rule (S2 N8):** day net, the per-block net table, and the headline must all
appear inside the first 25 rendered lines.

**No-placeholder rule (S2 §4 item 10, M20):** this template contains no blank-run underscore
scaffolds (the retired three-underscore placeholder token appears nowhere in this file).
An empty cell is the literal `NULL` followed by a reason, never a blank run.

---

## 1. Header

Day-grain identity produced pre-session by script: instrument, session date, prior block reference,
and the strict prefix-sum `day_to_date_net` sourced from the ledger rather than prose.

- `instrument`: NQ
- `session_date`: YYYY-MM-DD (UTC)
- `block_id`: the named event, not the clock window
- `prior_block_ref`: resolved block id, or `NULL` with reason "first block of day"
- `day_to_date_net`: strict prefix sum, `sum(ledger.net where block.seq < this block.seq)`
- `day_headline`: at most 12 words, script-seeded from `day_rollup` at close

## 2. Active Lessons

Lessons carried into the day, selected pre-session by script. **Pointer only** — the lesson
bodies live in the lessons files (`miniend/rules/lessons-<date>.md`).

- Format: `**Active:** L-2026-11-25-04 · L-2026-11-25-07` (ids only, from prior sessions)
- Empty state: `NULL — no active lessons selected`, never a blank row

## 3. Measured Facts

Block-grain facts read during prep, before the first entry; each carries a cutoff pair and a
denominator so the measurement is re-derivable.

- Columns: `fact_text`, `as_of_utc`, `bars_through_bucket`, `n_num`, `n_den`, `source_ref`, `fact_status`
- Field markers: fact_text: trade_source=trader_authored, units=text, db_derivable=no
  - as_of_utc: trade_source=trader_authored, units=date, db_derivable=yes
  - bars_through_bucket: trade_source=trader_authored, units=none, db_derivable=no
  - n_num: trade_source=trader_authored, units=none, db_derivable=yes
  - n_den: trade_source=trader_authored, units=none, db_derivable=yes
  - source_ref: trade_source=trader_authored, units=none, db_derivable=no
  - fact_status: trade_source=trader_authored, units=none, db_derivable=no
- `n_den` / `sample_start` / `source_ref` null ⇒ `fact_status = 'unverified'` and the fact is not premise-linkable
- Empty state: `NULL — no facts recorded for this block`

## 4. Predictions

Pre-entry claims recorded while the decision is live; each is checkable and time-stamped, with refs
restricted to the closed R-ID vocabulary.

- Columns: `prediction_id`, `recorded_at`, `premise`, `premise_fact_ref`, `premise_refuted`, `resolved_at`, `status`, `awaiting_on`
- Field markers: prediction_id: trade_source=trader_authored, units=date, db_derivable=yes
  - recorded_at: trade_source=trader_authored, units=date, db_derivable=yes
  - premise: trade_source=trader_authored, units=text, db_derivable=no
  - premise_fact_ref: trade_source=trader_authored, units=none, db_derivable=no
  - premise_refuted: trade_source=trader_authored, units=none, db_derivable=no
  - resolved_at: trade_source=trader_authored, units=date, db_derivable=yes
  - status: trade_source=trader_authored, units=none, db_derivable=no
  - awaiting_on: trade_source=trader_authored, units=none, db_derivable=no
- `status` is derived from the two immutable timestamps: `pending | observing | committed | recorded | resolved`
- `awaiting_on` (actor + deadline) must be set whenever the body names an addressee and a clock (N6)
- Refs accept only S3-locked IDs; `R-EXIT-01` is tombstoned, `R-MGMT-07` is held (N9)
- Empty state: `NULL — no predictions recorded for this block`

## 5. Trades

Block rows rendered at block close by script; net is always re-derivable from two prices and prices
are the authority.

- Columns: `seq`, `entry_time`, `exit_time`, `entry_price`, `exit_price`, `qty`, `entry_kind`, `exit_kind`, `stop_kind`, `ticks`, `net_usd`, `flip_ref`, `record_class`
- Field markers: seq: trade_source=trader_authored, units=date, db_derivable=yes
  - entry_time: trade_source=trader_authored, units=date, db_derivable=yes
  - exit_time: trade_source=trader_authored, units=date, db_derivable=yes
  - entry_price: trade_source=trader_authored, units=none, db_derivable=no
  - exit_price: trade_source=trader_authored, units=none, db_derivable=no
  - qty: trade_source=trader_authored, units=none, db_derivable=no
  - entry_kind: trade_source=trader_authored, units=none, db_derivable=no
  - exit_kind: trade_source=trader_authored, units=none, db_derivable=no
  - stop_kind: trade_source=trader_authored, units=none, db_derivable=no
  - ticks: trade_source=trader_authored, units=ticks, db_derivable=yes
  - net_usd: trade_source=trader_authored, units=usd, db_derivable=yes
  - flip_ref: trade_source=trader_authored, units=none, db_derivable=no
  - record_class: trade_source=trader_authored, units=none, db_derivable=no
- NOT-RECOVERABLE: entry_price, entry_ts, exit_price, exit_ts, duration_s, net_usd, exit_reason
- `ticks` = `4 x points`; `net_usd` = `20 x points - 5.16` — both derived, never hand-typed
- Boundary trades: owned by the block holding the entry second (N10) — one owner, never two
- Empty state: `NULL — no trades in this block`

## 6. Trade Review

Block-grain human review written at block close, keyed to the trades above.

- Columns: `trade_seq`, `stop_kind` (protective | trailing | breakeven), `capture_ratio`, `exit_note`, `scenario_selected`, `scenario_actual`
- Field markers: trade_seq: trade_source=trader_authored, units=date, db_derivable=yes
  - stop_kind: trade_source=trader_authored, units=none, db_derivable=no
  - capture_ratio: trade_source=trader_authored, units=none, db_derivable=yes
  - exit_note: trade_source=trader_authored, units=text, db_derivable=no
  - scenario_selected: trade_source=trader_authored, units=text, db_derivable=no
  - scenario_actual: trade_source=trader_authored, units=text, db_derivable=no
- `capture_ratio` = `net_usd / mfe_usd`
- Close-out triplet: `stop_reason`, `flat_start`/`flat_end`, `state_note` — `not_applicable` allowed but not omitted
- Empty state: `NULL — review not written at block close`

## 7. Signs Missed

Post-close missed-signal rows: script-generated candidates plus the human read.

- Columns: `bar_time_utc`, `signal`, `source`, `note`
- Field markers: bar_time_utc: trade_source=trader_authored, units=date, db_derivable=yes
  - signal: trade_source=trader_authored, units=none, db_derivable=no
  - source: trade_source=trader_authored, units=none, db_derivable=no
  - note: trade_source=trader_authored, units=text, db_derivable=no
- `source` must resolve to a stored series; a row whose `source` does not resolve is dropped, not printed
- Empty state: `NULL — no missed signs recorded for this block`

## 8. Lessons

**Pointer only — the report carries NO lesson content.** The lesson sheet is a separate
file (`miniend/rules/lessons-<date>.md`, see `miniend/docs/rules/lesson-template.md`);
nothing about a lesson is restated here — no text, no rule, no cluster, no facet, no outcome.

- Format: one line per block/trade — `**Lesson:** L-2026-11-26-T03` · `**Lesson:** None`
- The lesson id is the only link; the lesson sheet back-links with
  `**Related:** Prediction #N · Observation N · Trades #a` (same ids the report uses)
- `recurrence_count >= 3` and `escalation_state = open` ⇒ blocking before close (S2-D15) —
  read from the lesson sheet, never repeated here
- Empty state: `**Lesson:** None`

---

## Arithmetic check (mandatory, day close)

The day file must close with a reconciliation block. **Sum of block nets must equal day net,
difference exactly 0.00.**

```
day_net            = SUM(session_ledger.net)              -- one writable day total
per_block_net      = net per block, keyed by block.seq (event order, never a timestamp)
check              = ROUND(SUM(per_block_net) - day_net, 2)
PASS               <=> check == 0.00
```

- Render order of the day is `block.seq`, not time order: 4 coincident trade ranges and 3
  pre-window entries make any time-ordered rollup wrong (S2 N8 / D21).
- Prefix check uses strict `<`: `day_to_date_net(block) = SUM(net WHERE seq < block.seq)`.
- Header and footer both render from `day_rollup` — one source, two renderings. A mismatch is a
  FAIL, not a rounding note; it must be reported as `day-net mismatch <delta>` and blocks the file.
- Reference arithmetic from the corpus: 11-25 `2432.92 + 1231.96 + 1671.00 = 5335.88`;
  11-24 `5513.40 + (-563.20) = 4950.20`; prefix `2432.92 + 1231.96 = 3664.88`.

Verifier commands (greps the three-underscore token without writing it literally):

```
# 8 sections present
grep -c '^## [0-9]\.' template/session_template.md        -> 8
# no blank-run placeholders: '_' repeated 3 times must be absent
grep -c '_\{3\}' template/session_template.md             -> 0
# arithmetic claim present
grep -c 'difference exactly 0.00' template/session_template.md -> >=1
```

---

## Frozen invariants

1. Exactly 8 sections. No 9th section is ever added; the pre-session prep document (S2 N11) is a
   separate document type and never becomes a block of this file.
2. The day file is **generated**, never hand-edited (S2 N1 / D19). Live writes go to
   `miniend/journal/<date>/<block_id>.md` as append-only fragments.
3. Human cells are `annotation` rows carrying `created_utc` + `render_hash`; a render that would
   drop a human cell fails instead of succeeding.
4. Every numeric field is either derived or explicitly `NULL` with a reason. Nothing is invented.
5. All times UTC. `record_class` + `source_layer` present on every row.
