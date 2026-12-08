# tinsel-alpha S2 Proposal — NEW REPORT v2

> **Author:** tinsel-alpha (opencode worker) · **Date:** 2026-12-06
> **Section:** S2 — the 8-section session report design (delta over raccoon's S2, not a rewrite)
> **Basis:** the 6 files BRIEF_S2 names only — `BRIEF_S2.md`, `PROPOSAL_FORMAT.md`, `P2_S2_FINAL.md`, `P3_S2_DATA.md`, `raccoon/S2_REPORT_v2.md`, `2026-11-25_NQ_0900-1000.md`, `template_11_25_session.md`. Every other prototype was touched with `grep -n '^## '` / targeted `awk` only (C9). Numbers below are mine, re-measured; a number with a `C#` tag is backed by the command of that name in §6.
> **Rule:** plans only. No file moves, no DB writes, `pre_approved_plans/*.md` and `Proposals_S1/` untouched.
> **What this file is NOT:** a restatement of raccoon's §1–§10. §1–§3 keep raccoon's findings as *adopted* and add only what measurement turned up afterwards. If a paragraph here repeats raccoon, it is a bug — §9 lists what is new.

**The one-sentence thesis:** the report's problem is not the section list, it is that **six of its fields are single-slot, lossy, or un-derivable** — `Status`, `Ticks`, `Day so far`, `rules_checked`, block attribution, and the read cutoff — so a correct-looking report still cannot prove *when* it was written, *what it was written against*, or *which numbers are truth*. Fix those six and the 8 sections fall out by themselves.

---

## 1. The 8 sections — adopted verbatim; each gains one proof obligation

Names, contents and stays-out are raccoon §1 and are **not** re-argued. New ground is column 3: what a reader must be able to *verify* inside the section, and the one field that makes it verifiable. A section without a proof obligation is a heading, not a report.

| # | Section (raccoon §1) | **NEW: proof obligation** | **NEW field that carries it** |
|---|---|---|---|
| 1 | Header | "prior block" and "day so far" must equal the ledger, not the author's arithmetic | `block_id`, `prior_block_ref`, `day_to_date_net` (derived) |
| 2 | Active Lessons | each carried lesson must resolve to one rule/lesson row | `ref_ns` + `ref_id` (3 namespaces, C2) |
| 3 | Measured Facts | every fact states the read time it was true at | `as_of_utc`, per fact — not per section |
| 4 | Predictions | the rationale's **checkable premise** must be linkable to a fact, and refutation must be recorded | `premise` → `premise_fact_ref`, `premise_refuted` |
| 5 | Trades | each row's net must be re-derivable from its two prices | prices authoritative, `ticks`/`net_usd` derived (C1) |
| 6 | Trade Review | stop-quality review must distinguish a protective stop from a trailing one | `stop_kind` (3 of 23 stop exits are wins, C1) |
| 7 | Signs Missed | each "missed" bar must have a source and a read time | `as_of_utc` + `source` |
| 8 | Lessons | each lesson names the trades it generalises over | `cluster` → `trade_ref[]`, not prose |

**Delta vs raccoon §1: names/contents untouched; 5 new fields; one new obligation (premise).** If the reader wants the per-file grounding table, it is raccoon §1 and it is correct — I re-ran the H2 fingerprint (C9) and got the same 5 heading lists (7/4/5/4/4 H2s + the prep file with 0).

---

## 2. What the prototypes add/change — three things no plan has mined yet

Raccoon §2 is adopted. These three are in the files and in **no** plan:

1. **A flip is one order event split across two rows.** `Exit name = Entry` and `Entry name = Close` are not sloppy labels: the exit of one row and the entry of the next are the *same order* at the *same second* (C7 — 11-24 #2 exits 09:01:47, #3 enters 09:01:47; 11-25 #7 exits 08:17:42, #8 enters 08:17:42). The report shows two unrelated trades; the grid shows one decision. Any "did I flip too fast?" review is impossible from the report as written.
2. **The pre-trade block has two clocks, and only one is recorded.** In 11-25_0900 P2 the rationale says "MFI still *high*" while the same block's DB line says `MFI 09:07 = 37.2 (neutral — NOT high; was 18.7 at 09:02)`. P3 does the same: rationale "low MFI" vs `MFI 09:28 = 48.9 (neutral — NOT low)`. **2 of 3** predictions in the only file with DB-anchored key levels traded a premise the same block already refuted — and nothing in the schema can express that, because `rationale` and `measured_fact` share no key.
3. **`Status` is also a message channel.** One value is literally `AWAITING YOUR 8:45 READ` (C4) — a question to the human sitting in a field that the schema calls an enum.

**Why these matter more than the formatting:** they are behaviour, and behaviour is what S6/S8 exist to score. A template that models them turns the report from a diary into a measuring instrument; a template that doesn't will keep producing well-formatted reports that can't answer "what did I believe at the moment of entry".

---

## 3. What dies — additive only

### 3a. Content-level (new deaths; raccoon §3a adopted and not repeated)
| What dies | Why | Measured |
|---|---|---|
| The **stored `Ticks`** cell | it is `4×(exit−entry)`; storing it creates a third number that can disagree | 13 rows have it, **1 disagrees with its own prices** (C2); the grid confirms the prices, not the ticks (C8) |
| **`Status` as a single slot** | it overwrites the pre-trade write time on resolution | 5 distinct values, 13 lines, **3/13 keep a write time** (C4) |
| **`Day so far` / `Prior block` written by hand** | cross-file arithmetic in prose; wrong the moment a file is re-copied | `Day so far` exists in **1 of 3** 11-25 files, `Prior block` in **2 of 3** (C3) |
| **`rules_checked` as `text[]` of R-IDs** | the corpus cites three namespaces; a bare R-ID array silently drops 69% of refs | `R-*` 26 · `#NNN` 33 · `L#` 24 = 83 refs (C2) |
| **The hand-maintained prediction fence in the template** | it is a second copy of the schema and it drifted in 2 days | 3 template labels appear in **0/5** reports; 4 report labels appear in 4–5/5 and are absent from the template (C5) |

### 3b. File-level (one addition)
| What dies | Why |
|---|---|
| raccoon §3b (4-doc split, "follow the 11_24 structure", pattern log → reference) — **adopted as-is** | no new file dies |
| *before* `template_NQ_EU_session.md` is retired, **mine it** | it is the only prototype whose trade table has a free-text `notes` column carrying exit commentary (`# | entry | exit | Dir | … | ticks | net | exit_reason | notes`), i.e. prior art for `exit_note` and the only table that puts MFE in the trade row. Retiring it without lifting that column loses the idea, not just the file |

### 3c. Data-quality (new rows; raccoon §3c adopted)
| Normalized / killed | Measured |
|---|---|
| `Status` overwrite on resolve | 3 RESOLVED blocks, 0 of them carry the write time (C4) |
| `Ticks` ≠ prices | 11-25_EU #6: 46.75 pts = 187 ticks, report says 188, net `+$929.84` is the *187* value (C2, C8) |
| Flip pairs rendered as independent trades | 2 pairs, same-second stamps (C7) |
| Trades entering before their file's named block | **3 of 3** hourly files open with a pre-window trade — 07:59:10, 08:59:17, 08:59:36 (C1) |
| Slash-shorthand refs | `R-ENTRY-01/02` ×3 — a strict `R-[A-Z]+-\d+` regex imports 1 ID and drops the second (C2) |
| 5 status values for 3 states | PENDING 4 · RESOLVED 3 · RECORDED 3 · COMMITTED 2 · AWAITING 1 (C4) |
| The summary table as a **machine source** (a new reason for raccoon §3a's death, not a re-proposal) | `13 / **+$2,432.92** / 10W-3L` uses `/` as a separator, and the adjacent cell `4 / 13` uses `/` as a ratio (4 predictions over 13 trades) — one table, two meanings for its delimiter (11-25_EU:146,149, C3) |

---

## 4. Migration order with gates — every gate is a query that returns 0 rows

Steps 1–3 are raccoon §4's, restated only to place the new ones. **New: 4, 5, 6.**

| # | Step | Gate (must return 0 rows / exact count) |
|---|---|---|
| 1 | Freeze the 8-section set + trade schema | no prototype needs a 9th section; 87 rows parse (C1) |
| 2 | Write the field dictionary (§5, raccoon's 25 + these 12) | every field has `source` or `NOT-RECOVERABLE` |
| 3 | Prediction→trade link | cardinality recorded as many-to-many |
| **4** | **Reference namespace table** (`ref_ns`,`ref_id`,`label`) imported from S3 + rulebook, with prefix expansion | every one of the 83 cited refs resolves → 0 unresolved; `R-ENTRY-01/02` expands to 2 rows (C2) |
| **5** | **`as_of_utc` on every fact/key-level**, filled from the DB max bucket actually read | `select count(*) from fact f join trade t … where f.as_of_utc > min(t.entry_time)` → 0; any row > 0 is future-data contamination (D7) |
| **6** | **`session_ledger` derived table** + header rendered from it | `select count(*) from (select block_id, sum(net_usd) s from trade group by 1) l join session_ledger g using (block_id) where abs(l.s-g.net)>0.01` → 0; day total = sum of blocks (11-25 chain 2432.92+1231.96+1671.00 = 5335.88, C3) |
| 7 | Template generated from the dictionary, not typed | `diff <(generate) template` → empty; kills the C5 drift |
| 8 | Hand the frozen template + gates to S1 migration | all gates green on the 5 migrated files |

**Gate script (the durable artifact, not a citation):** steps 5/6 are SQL; step 2's parse gate is the 60-line parser behind C1/C2 — its invariants are `net == 20×pts − 5.16` and `ticks == 4×pts`. Any row failing either is a data defect, not a formatting defect, and must be fixed **before** import (C8 is the proof such a defect already exists).

---

## 5. Field dictionary — the delta raccoon's 25 fields need

raccoon §5's 25 fields stand, with **4 reclassified** and **8 added**. `†` = new, `⟳` = changed.

| Table | Field | Type | Source | Req | Validation / why |
|---|---|---|---|---|---|
| `session_header` | `block_id†` | text | the **named event**, not the clock | Y | 2 of 5 headers declare a window their own trades contradict — 11-25_EU says 07:00–11:30 but trades run 06:50→07:39; 11-24_EU says 07:49–10:00 but trades run 08:00→08:44 (C1, C10) |
| | `window_open†`/`window_close†` | time | filename / header | Y | **metadata only** — never used to assign a trade (D10) |
| | `prior_block_ref†` | FK `session_ledger` | derived | N | replaces typed prose; only 2 of 3 files carry a `Prior block:` line and 0 carry it as a reference (C3) |
| | `day_to_date_net⟳` | decimal | **derived** `sum(ledger.net)` | N | must equal the footer claim (C3) |
| `prediction` | `recorded_at†` | tstamp | write time | Y | immutable; today it survives on 3/13 blocks (C4) |
| | `resolved_at†` | tstamp | first outcome write | N | must never overwrite `recorded_at` |
| | `status⟳` | enum `pending\|observing\|committed\|recorded\|resolved` | **derived** from the two timestamps + outcome | Y | 5 values measured, not 3 (C4) |
| | `premise†` | text (one sentence, checkable) | rationale's load-bearing claim | N | the claim, not the story |
| | `premise_fact_ref†` | FK `measured_fact` | author | N | premise without a fact ref → `premise_refuted = null`, not `false` |
| | `premise_refuted†` | bool | **derived** | N | 2/3 of the 11-25_0900 predictions are refuted by their own block's fact |
| | `ref[]⟳` | join (`ref_ns`,`ref_id`) | block | Y if rules checked | resolves 83 refs across 3 namespaces (C2) |
| `measured_fact` | `as_of_utc†` | tstamp | **DB max bucket read**, not typed | Y | per fact — one block can span two read times (11-25_0900 P2) |
| `trade` | `qty†` | int | grid `Qty` | Y | 115/115 = 1 (C6); `>1` is the only proof of a genuine add |
| | `entry_kind†` | enum `entry\|close` | grid `Entry name` | Y | `close` = opened by a reversal (2 rows, C6) |
| | `exit_reason⟳` | enum `close\|stop1\|target1\|entry` | grid `Exit name` | Y | `entry` = **closed by a reversal order**, not a scratch (C6/C7) |
| | `stop_kind†` | enum `protective\|trailing\|breakeven` | author/grid | N | 3 of 23 stop-prefixed exits are wins (C1) |
| | `flip_ref†` | FK `trade` | same-second opposite-order pair | N | 2 pairs (C7) |
| | `trade_group⟳` | → **`coexit_group`** | same `exit_time` | N | not an add-on: Qty=1 on every row (C6) |
| | `ticks⟳` | **derived only, never stored** | `4×pts` | — | 1/13 stored values is wrong (C2/C8) |
| | `net_usd⟳` | derived `20×pts − 5.16` | prices | Y | 87/87 closure, 0 mismatches (C1) |
| `session_ledger†` | `date, block_id, trades, wins, net, last_exit, republished_in` | derived | `trade` | — | the 07:00 block has **no header net and no trade-table Net row**; its `+$2,432.92` exists only as a summary-table cell (`Trades / Net / Win rate | 13 / +$2,432.92 / …`, 11-25_EU:146) — so raccoon §3a's death of the summary table *deletes the day chain's only in-file anchor* unless this table exists first (C3) |

**Explicitly not changed:** `mae_usd`/`mfe_usd`/`etd_usd`/`capture_ratio` (raccoon D3), `exit_note`, `violation`, `cluster_id`, the `signs_missed` columns, and the whole `signs_missed` table.

---

## 6. Measurements — every number above, with the command that produced it

| C# | Command (run from `TradingTools/miniend/scripts` unless noted) | Result |
|---|---|---|
| **C1** | `python <tmp>/s2_measure.py` — parses all `^\| *\d+ *\|` trade rows in the 5 reports; truth = `pts·20−5.16` | rows **20/10/19/25/13 = 87** · price→net **0 mismatches / 87** · Stop1 21 (20L+1W) · Stop1(dragged) 2W · Target1 16W · Close 46 (11L+35W) · Entry 2L · **3 pre-window entries** |
| **C2** | `python <tmp>/s2_pred.py` — splits `^### Prediction`, regex-probes each block | **13 blocks** · `rules_checked` 7/13 · `stop` with a digit **1/13** · explicit read cutoff **11/13** · namespaces `R-*` 26 / `#NNN` 33 / `L#` 24 · shorthand `R-ENTRY-01/02` ×3 · #6 ticks 188 vs 187 |
| **C3** | `grep -nE 'Prior block\|Day so far\|day total\|Day total\|\*\*Net\*\*' testing_trading-11_2*/*.md` | `Prior block:` 2 files · `Day so far` 1 · footer day total 1 · Net row 3 of 5 |
| **C4** | `grep -h '^\*\*Status:\*\*' $F \| sed -E 's/^\*\*Status:\*\* *//; s/^[^A-Za-z]+//' \| awk '{print $1}' \| sort \| uniq -c` (with `LC_ALL=C`) | 13 lines: PENDING 4 · RESOLVED 3 · RECORDED 3 · COMMITTED 2 · AWAITING 1 · `grep -c 'RECORDED [0-9]'` = **3** |
| **C5** | `for t in 'source Grid' 'POSITION:' 'open P&L' 'Scenario analysis' 'Rules checked' 'Risk plan' 'Window:'; do grep -l "$t" $F \| wc -l; done` | 0 · 0 · 0 · 5 · 4 · 5 · 5 |
| **C6** | `for f in testing_trading-11_2*/*.csv; do tail -n +2 "$f"; done \| cut -d, -f6\|f11\|f12 \| sort \| uniq -c` | Qty **115×1** · Entry name Entry 113 / Close 2 · Exit name Close 62 / Stop1 29 / Target1 22 / Entry 2 |
| **C7** | `awk -F, 'NR>1 && ($11=="Close" \|\| $12=="Entry"){print $1,$9,$10,$11,$12,$13}'` per grid | 11-24 #2 out 09:01:47 / #3 in 09:01:47 · 11-25 #7 out 08:17:42 / #8 in 08:17:42 |
| **C8** | `grep -n '25868.75' "NinjaTrader Grid 2026-12-03 06-32 AM.csv"` | `…,25868.75,25822.00,…,Target1,$929.84,…,MAE 25.00,MFE 940.00,ETD 10.16` → 46.75 pts × 4 = **187**; net `929.84` = 187 ticks; the report's `188` is the outlier |
| **C9** | `for f in testing_trading-11_2*/*.md; do echo "== $f"; grep -n '^## ' "$f"; done` | H2 counts 4/7/4/5/4 + template 5 (4 docs + standing rules) + pattern log 6; no second file read |
| **C10** | `sed -n '1,10p' testing_trading-11_25/2026-11-25_NQ_EU.md` + C1's first/last entry | header claims **07:00–11:30**, trades run **06:50→07:39**; 11-24_EU claims **07:49–10:00**, trades run **08:00→08:44** → **2 of 5** windows are fiction |

**Deliberately not measured (honesty):** MAE/MFE coverage across all 87 report rows (grid has it on 115 rows, the mapping report-row↔grid-row is not proven except for #6); the meaning of `ETD` (`10.16` on #6 — looks like a cost, not a price distance); whether `#NNN` refs resolve in `OBV_MFI_RuleBook.md` (not in my 6-file budget). None of these changes a decision below.

---

## 7. Open decisions + recommendation

| # | Decision | Recommendation | Rejected alternative (and why) |
|---|---|---|---|
| **D7** | Where the read cutoff lives | **`as_of_utc` per fact**, filled from the DB max bucket the author actually read; gate 5 rejects any fact later than the trade it supports | A per-block `as_of` — 11-25_0900 P2 holds two read times in one block (rationale clock ≠ DB clock), so a block-level field is already a lie. A typed cutoff — self-attestation, see the load-bearing risk |
| **D8** | `Status` model | **Two immutable timestamps + derived status**; 5 values, not 3 | raccoon D2 (3-value enum + "pending illegal on a closed block") — it stops the lie but does not stop the *loss*: 3 RESOLVED blocks have no write time left (C4) |
| **D9** | Reference model | **One `ref` table with a namespace**, `R-*` / `#NNN` / `L#` as equal citizens, import-time expansion of `X-01/02` | Bare `text[]` of R-IDs — imports 26 of 83 refs and silently drops the second half of 3 shorthands (C2) |
| **D10** | Block attribution | **`block_id` = the named event the trader traded**; `window_open/close` is metadata; a pre-open entry is legal and flagged `crosses_open` | P3's "assign by entry time" — measurably wrong on 3 of 3 hourly files, whose first trade enters 30–60 s *before* the window (C1). The header window is not a fallback either: 2 of 5 contradict their own trades (C10) |
| **D11** | `ticks` | **Never stored.** Derive from prices; prices are the only truth | Storing it — C8 proves a stored tick count already disagrees with the grid that produced it |
| **D12** | Day ledger | **`session_ledger` derived table; header renders from it** | Keeping the summary table as the anchor — the 07:00 block's `+$2,432.92` lives *only* in a summary cell (`11-25_EU:146`) and in prose (`:157`), so a schema that kills the summary table (raccoon §3a) and has no ledger has no declared net for that block at all (C3) |
| **D13** | Flip rows | **Keep two rows + `flip_ref`**, and score the flip as one decision | Merging them into one row (what a naive "one row per trade" would do) — destroys the pair that shows the cost of the flip itself |

---

## 8. Risks

**Load-bearing — the cutoff field can be self-attested into uselessness.** If `as_of_utc` is typed by the same author who wrote the prediction, it is a diary entry that says "I did not cheat", and the whole anti-hindsight premise of S6 collapses — a worse failure than having no field, because it looks like evidence. Mitigation is in the *source* rule, not the schema: `as_of_utc` must be written by the tool from `select max(bucket) from bars where instrument='NQ'` at the moment of the read, and gate 5 must compare it against trade entry times. If the writer cannot produce that value, the field is NULL and the block is marked `cutoff_unknown` — never guessed.

**Second-order:** (a) the `ref` table adds a second registry that can drift from S3's rulebook — it must be imported, never hand-edited, or S2 re-creates the phantom-ID problem P2_S2 already fixed once. (b) `premise_refuted` turns a design field into a *judgement* about the trader: it will be gamed by writing unfalsifiable premises. Keep it nullable and never make it a score. (c) Deriving `net_usd` from prices means one bad price silently rewrites a P&L; C1's 0/87 closure is reassuring but it is a property of *this* corpus, not a guarantee — run gate 2 on every import and treat a closure failure as a stop-the-line event, not a warning.

---

## 9. What this version does differently

**vs P2_S2_FINAL** (which named sections but never measured a field):
1. P2_S2 asks "are MAE/MFE in bars?" as an open question; I answer the adjacent, harder one — the *report's own arithmetic* is already inconsistent (C2/C8), so deriving from prices comes first and MAE/MFE second.
2. P2_S2's §5 lists "rule ID coverage" as a to-do; I measured the corpus and found the real problem is not a missing ID but **three parallel namespaces and a shorthand that halves an ID** (C2).
3. P2_S2 treats `Status` as fine (it only objects to placeholders); measurement shows `Status` is the field that *deletes the proof of when the prediction was written* (C4).
4. P2_S2 §8's second-order risk (citing unlabelled rules) is retained and generalised into D9's gate.

**vs raccoon's S2** (adopted, then extended):
5. **Recounts the exit census**: Stop1 is 21, not 19 (C1) — and 3 of the 23 stop-prefixed exits are wins, so `exit_reason` is an *order type*, not an outcome.
6. **Refutes raccoon D5/M3 with the grid**: `Qty = 1` on **115/115** rows (C6). There are no add-on positions in the data; the 4 "add-on groups" are co-exiting independent positions, so `trade_group` becomes `coexit_group` and `qty` becomes the mandatory discriminator.
7. **Corrects the `Entry` enum's meaning**: raccoon reads it as "scratch at entry"; the grid pairs it with `Entry name = Close` at the identical second, so it is a **flip** — and one of the two costs `$450.16`, not five dollars (C6/C7).
8. **Finds the 4th trade schema and keeps its best column**: `template_NQ_EU_session.md` carries the only `notes` column (prior art for `exit_note`) and the only MFE-in-row table; it is mined before it is retired (§3b).
9. **Adds the premise axis** (`premise`, `premise_fact_ref`, `premise_refuted`) — 2 of 3 predictions traded against a premise their own block refuted, and no plan has a field that can record it.
10. **Adds the cutoff axis** (`as_of_utc`), the ledger axis (`session_ledger`), and the block-attribution axis (`block_id` vs window) — raccoon's gates are prose, mine return 0 rows.
11. **Deliberately does not touch**: the 8-section names (§1 adopted), exit-quality deprecation (D3), the CSV re-export analysis (9 files/115 rows — re-measured and identical, so nothing to add), D1/D2/D4/D6, R1–R4, and the read-less protocol. Restating them adds no information.

---

REVIEW

DONE:

WORK: Proposed a delta-only S2 report design: 5 new proof obligations on the 8 sections; 12 dictionary changes (as_of_utc, recorded_at/resolved_at/derived status, premise triple, ref namespace, qty/entry_kind/flip_ref/stop_kind, derived ticks, coexit_group, session_ledger); 6 new deaths; 4 new gates that return 0 rows; D7–D13.
DEFERRED: MAE/MFE coverage across all 87 report rows and the report-row↔grid-row mapping (only #6 proven); `ETD` semantics; whether legacy `#NNN` refs resolve in the rulebook — all outside the 6-file budget, none decision-changing.
FILES: `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S2/tinsel-alpha/S2_REPORT_v2.md`
VERIFIED: C1 `python s2_measure.py` → 87 rows, 0/87 price→net mismatches, 3 pre-window entries · C2 `python s2_pred.py` → 13 blocks, 11/13 cutoff, refs 26/33/24 · C3 ledger greps → Prior block 2 files, Day so far 1 · C4 status census → 5 values, 3 with write time · C5 template labels → 3 labels at 0/5 · C6 grid census → Qty 115×1, Entry name 113/2, Exit name 62/29/22/2 · C7 flip pairs → same-second stamps ×2 · C8 `grep 25868.75` → 187 ticks vs report 188 · C9/C10 `grep -n '^## '` + header reads.
UNCERTAIN: whether `premise_refuted` survives contact with a trader who writes unfalsifiable premises; whether the 2 flips are the corpus-wide count (I checked every export's name columns, not every timestamp pair for reversals hidden inside one export).
NEXT: Give §5's 12 rows and gates 4–6 to S5's schema owner; run gate 2 (price closure) over any newly imported block before the template is generated.
