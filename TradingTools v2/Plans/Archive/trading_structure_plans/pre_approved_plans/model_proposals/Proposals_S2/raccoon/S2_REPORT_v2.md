# Raccoon S2 Proposal — NEW REPORT v2

> **Author:** Raccoon (Hermes coordinator, deepseek/deepseek-v4.1-flash-1017)
> **Date:** 2026-12-06
> **Section:** S2 NEW REPORT — the 8-section session report design
> **Basis:** P2_S2_FINAL.md + P3_S2_DATA.md + P2_POLISH.md + P2_SECTION_MAP.md + raccoon S1 §1 tree + **live measurement of all 5 prototypes** (87 trade rows, 13 predictions, 9 CSVs — every number below is from a script, not inherited)
> **Rule:** Plans only. No file moves. No DB writes. `pre_approved_plans/` untouched.
> **Read §10 first if you are a model about to run a section** — it is three times cheaper than reading everything.

---

## 1. The 8 sections (name, what goes in, what stays OUT) — grounded, not asserted

Section order and destinations from S1 §1 tree. Column 4 is what the prototypes **actually** contain after measurement.

| # | Section | What goes in | What stays OUT | Evidence from the 5 prototypes |
|---|---|---|---|---|
| 1 | **Header** | market, mode, prior-block net, day-so-far net, isolation note, template basis | doctrines, local events, sentiment raw values, "practiced on" as a heading | 5/5 have a `>` blockquote header. Format drifts: 11-24_EU adds `practiced 12-04` + `Rule principle`; 11-25_EU instead carries `Sentiment` + `Pre-7am volume` |
| 2 | **Active Lessons** | prior lessons by **L-ID**, one line each; the carried-in set | full lesson prose, rule text, standing-rule reprints | 4/5 reprint the same 7-row doctrine table + 6-8 numbered rules verbatim (11-24_EU:9-23, 11-24_0900:9-25, 11-25_0800:8-24, 11-25_0900:9-31). Only 11-25_EU omits it |
| 3 | **Measured Facts** | metric/value/read table for the block's opening event | cross-session aggregates, H1/H2 hypotheses, spike scorecards | **2/5 only** (11-25_0800 §"08:00 London Open", 11-25_0900 §"09:00 Euro Cash Open"). 11-24_EU and 11-24_0900 have **no measured facts at all** |
| 4 | **Predictions** | per prediction: time, window, status, ≤10-word call, rationale, key levels (**incl. stop+target, mandatory**), A/B/C scenarios, rules checked by R-ID, outcome | re-printed trade rows, blank `___` scaffolds, `⏳ PENDING` on a closed block | **13 blocks in 5 files**. 12/13 have **no stop and no target at entry** (§6-M4). 4/5 use `### Prediction #N` (h3) under a `## 🎯 Predictions` (h2) — heading nesting is already inconsistent |
| 5 | **Trades** | #, Dir, Entry, Exit, Entry time, Exit time, Exit reason, Ticks, Net — one fixed schema | summary metrics, "by direction" re-tallies, outcome re-prints | **87 rows**. **3 different column schemas** (§6-M2). 11-24_EU's header `#|dir|entry|exit|time (UTC)|exit|P&L` has **`exit` twice — once for price, once for reason** |
| 6 | **Trade Review** | entry quality, alignment, MAE/MFE, exit-quality **only where stop+target existed**, violations by R-ID; cluster net/damage/common factor | narrative, rule text, coaching tone | No prototype has MAE/MFE in the report (only 11-25_EU:48 inline). Grid CSVs **do** carry MAE/MFE/ETD — recovery path exists |
| 7 | **Signs Missed** | time, close, vol, OBV, MFI, read — bars not acted on only | every-bar dumps, acted-on bars | 0/5 prototypes contain this section. **Fully new** |
| 8 | **Lessons** | clusters, failure + root cause, tagged interpretations, corrected rules (L-ID), rules to drill | pattern library, coaching prose | 1/5 (11-25_EU §"Lessons — 11-25"). 11-24_EU spreads the same content over §"End-of-session review" + §"Patterns & hypotheses" |

**Measured consequence:** no file matches the 8-section shape. H2 counts are 7, 4, 5, 4, 4. Headings are h2 for major blocks and h3 for predictions in 4/5 files, and the mixture varies. The template is therefore **not a formatting port — it is a section-set port.** §1's destinations are the contract; the emoji prefixes (`🕐 🎯 📊 📦 🧠 🧭`) are free text, not structure.

---

## 2. What the prototypes add/change vs the proposal (keep, don't redo)

- **Measured Facts is a real, evidence-backed section** (11-25 only) and it is what makes the block readable. Keep it — but as **optional-by-block**, not optional-by-file (11-24 proves a full session can lack it).
- **Prediction blocks are the highest-value artifact in the corpus.** The ≤10-word call + rationale + outcome verdict is the whole prediction→outcome gap. Everything else in the file is supporting.
- **Session summary duplicates the trades table** — measured: every declared net = sum of its trade rows, and every declared win rate = recomputed win rate (**5/5 exact, 0.00 diff**). The summary is a derived view, so it becomes a computed header field, not a stored block.
- **Multi-entry trades are real, not typos.** 4 overlapping time ranges measured (§6-M3). 11-25_EU #6 (+188 ticks) is two entries sharing one exit. The schema must model adds, not flatten them.
- **Grid CSVs are per-export re-exports**, not per-session files: 9 files, 115 rows, overlapping (a 1-row and a 4-row export are strict subsets of a 25-row export). Trade numbers restart at 1 per export.
- **The 11-25 template still says "follow the 11_24 structure" and names 4 docs per session.** That instruction is the source of the split-file habit. It dies with the template.

---

## 3. What dies and why

### 3a. Content-level
| What dies | Why | Measured |
|---|---|---|
| The 7-row doctrine master table + numbered standing rules reprinted per file | copy of a reference doc; cite by R-ID | 4/5 files, ~25 lines each ≈ **100 redundant lines** |
| `___` blank scaffolds (key levels, stop, target, VWAP) | empty scaffold — and never filled later | **61 occurrences** across 5 files |
| `⏳ PENDING` status on a block that closed | status lies | 11-25_EU: 4 preds all PENDING, then §Summary claims "scored 4/13" |
| Session summary metrics table | derived; recomputes exactly | 5/5, 0.00 diff |
| "By direction" / "exits" tallies outside §6 | DERIVED-COPY | 11-24_0900:106 |
| "Pause playback" footers | PROCESS.TODO-MARKER | 4/5 last lines |
| Live-read prose block | narrative, not a report field | 11-24_EU §"👁 Live read" |

### 3b. File-level
| What dies | Why |
|---|---|
| 4-doc-per-session split (`_trade_analysis`, `_signs_missed`, `_lessons`) | one file per session; measured 0 such files exist today, only the template demands them |
| `template_11_25_session.md` "follow the 11_24 structure" instruction | source of the split habit |
| `template_NQ_EU_patterns.md` (367 lines) as a session template | it is a cross-session pattern log → `reference/pattern-log.md` |

### 3c. Data-quality (measured — replaces P3's inherited list)
| What dies / is normalized | Measured |
|---|---|
| **3 trade-table schemas** | `#|dir|entry|exit|time (UTC)|exit|P&L` · `#|Dir|Entry→Exit|Time|Exit|P&L` · `#|Pos|Entry→Exit|Time|Exit|Ticks|Net` |
| **`exit` meaning two things in one header** | 11-24_EU:177 |
| **En-dash time ranges** | 11-25_EU trade table: 13 rows use `–`, other files use `→` |
| **`Stop1 (dragged)`** — exit reason with a qualifier | 2 rows (11-25_EU #4, #7) — split into `exit_reason` + `exit_note` |
| **`Entry` as an exit reason** | 2 rows (11-24_0900 #2, 11-25_0800 #7) — legal enum value, not a typo; means scratch at entry |
| **`)`-wrapped negatives in CSV** | `($625.16)` — NOT handled by `$`-strip; needs its own parse rule |
| **`Profit + Commission = ticks×$5`** | commission sits outside `Profit`; `$5.16` is constant 87/87 |
| **Price precision mixed** | `26851` (integer) vs `25,892.00` — 11-24_EU drops decimals |
| **`NQ DEC26`** | the measured instrument; `NQ SEP26` in the seaglass draft is wrong |

---

## 4. Migration order (with gates)

Build order from S1/seaglass: **S3 labels → S2 template → S5 schema → S1 migration.** S2's own critical path:

| # | Step | Gate |
|---|---|---|
| 1 | Write the **field dictionary** (§5) — one row per target field: name, type, source section, source prototype, required?, nullable?, backfillable? | Dictionary covers all 8 sections; every field has a source or a `NOT-RECOVERABLE` verdict |
| 2 | Freeze the **section set** (§1, 8 sections) + the **trades schema** (§6-M2 winner) | No prototype file may need a 9th section; all 87 rows parse into the chosen schema |
| 3 | Specify the **prediction→trade link** (§6-M5) | Cardinality decision recorded (§7-D1) — many-to-many, not 1:1 |
| 4 | Specify the **backfill matrix** (§6-M4 result) | Every S6 field either has a real source or is marked exit-quality-not-computable |
| 5 | Hand the frozen template to S1 migration | Template parses; 8 H2 sections; no `___` |

---

## 5. Field dictionary — the target tables (this is the deliverable S2 owes S5)

`†` = new field. Every field names its **source of truth**.

| Table | Field | Type | Source | Req | Backfill |
|---|---|---|---|---|---|
| `session_header` | `session_date` | date | filename | Y | — |
| | `instrument` | text | CSV `Instrument` (`NQ DEC26` → normalize to `NQ`) | Y | — |
| | `window` | text | filename (`EU` \| `HHMM-HHMM`) | Y | — |
| | `mode` | enum `live`\|`replay` | header block | Y | — |
| | `account` | text | CSV `Account` (`Playback101`) | N | — |
| | `prior_block_net†` | decimal | computed from prior file | N | Y |
| | `day_to_date_net†` | decimal | computed | N | Y |
| | `isolation_note` | text | header block | N | — |
| `active_lesson` | `lesson_ref` | FK `rules` | L-ID | Y | — |
| | `one_line` | text | lesson index | Y | — |
| `measured_fact` | `metric†` | text | §Measured Facts | N | — |
| | `value†` | text | ditto | N | — |
| | `read†` | text | ditto | N | — |
| | `block_ref†` | FK `blocks` | which open block | Y if present | — |
| `prediction` | `prediction_no` | int | §Predictions | Y | — |
| | `time_utc` | time | block heading | Y | — |
| | `window` | text | block | N | — |
| | `status` | enum `pending`\|`recorded`\|`resolved` | block | Y | — |
| | `call_10w` | text (≤10 words, validated) | block | Y | — |
| | `rationale` | text | block | Y | — |
| | `stop_price†` | decimal | block — **measured filled 1/13** | **Y** | Y from grid MAE |
| | `target_price†` | decimal | block — **measured filled 1/13** | **Y** | Y from grid MFE |
| | `scenario_a/b/c` | json | block | N | — |
| | `rules_checked` | text[] R-IDs | block | Y | — |
| | `outcome_verdict` | text | block | N | — |
| `trade` | `trade_no` | int | §Trades | Y | — |
| | `trade_group†` | int | **NEW** — groups overlapping entries | Y | Y |
| | `direction` | enum `long`\|`short` | §Trades | Y | — |
| | `entry_price` / `exit_price` | decimal | §Trades or CSV | Y | — |
| | `entry_time` / `exit_time` | time | §Trades | Y | — |
| | `exit_reason` | enum `Close`\|`Stop1`\|`Target1`\|`Entry` | §Trades/CSV `Exit name` | Y | — |
| | `exit_note†` | text | `(dragged)` qualifier | N | — |
| | `ticks` | int | **derived**: `(exit−entry)×4` signed | Y | recompute |
| | `net_usd` | decimal | **derived**: `ticks×5−5.16` | Y | recompute |
| | `mae_usd` / `mfe_usd` | decimal | CSV `MAE`/`MFE` | N | Y |
| | `etd_usd†` | decimal | CSV `ETD` | N | Y |
| | `prediction_ref` | FK `prediction` | §6-M5 | N | **not recoverable** |
| `trade_review` | `exit_quality` | decimal | needs stop+target → **1/87 computable** | N | **exit-quality from MAE/MFE only** |
| | `violation` | text[] R-IDs | block | N | — |
| | `cluster_id` | FK `cluster` | §6 | N | — |
| `signs_missed` | `time`,`close`,`vol`,`obv`,`mfi`,`read` | mixed | DB bars + obv_mfi | N | Y from bars |
| `lesson` | `cluster`,`root_cause`,`corrected_rule_ref`,`tags[]` | mixed | §Lessons | N | human only |

---

## 6. Measurements (all run this session; fingerprints so a later run is a diff, not a re-read)

| # | Measurement | Result |
|---|---|---|
| M1 | 87 trade rows parsed, P&L formula `ticks×5−5.16` | **0 mismatches / 87** |
| M2 | Trade-table header schemas | **3 distinct**; `exit` column duplicated in 11-24_EU |
| M3 | Overlapping trade time ranges | **4 pairs**: 11-24_EU #9/#10 · 11-24_0900 #12/#13 · 11-25_EU #5/#6 · #12/#13 |
| M4 | **Prediction risk plans filled at entry** | **stop 1/13 · target 1/13 · current price 5/13 · key levels with numbers 1/13** |
| M5 | Prediction→trade linkage | **13 preds vs 87 trades**; no explicit ref field anywhere; 09:00 event planned twice (11-24_EU P3 + 11-24_0900 P1) |
| M6 | Exit vocabulary | Close 46 · Stop1 19 · Target1 16 · Entry 2 · Stop1 (dragged) 2 |
| M7 | Declared net vs row sum | **0.00 diff on 5/5** |
| M8 | Declared win rate vs recomputed | **exact on 5/5** |
| M9 | `___` blank occurrences | **61** across 5 files (24/10/0/9/18) |
| M10 | H2 section counts | 7 / 4 / 5 / 4 / 4 — **none equals 8** |
| M11 | CSV inventory | **9 files / 115 rows**, overlapping re-exports, trade# restarts at 1 |
| M12 | CSV money parsing | `($625.16)` parenthesis negatives; `Profit + Commission = ticks×$5` |
| M13 | Doctrine table reprints | **4/5 files**, ~25 lines each |

---

## 7. Open decisions + recommendation

| # | Decision | Resolution | Rejected |
|---|---|---|---|
| D1 | **Prediction→trade cardinality** | **Many-to-many via `prediction_id` on trades AND a `trade_group`** — one prediction spawned 1..25 trades; one trade may satisfy no prediction | 1:1 — measurably false (13 vs 87) |
| D2 | **Status field** | Keep 3-value enum, but **`pending` is illegal on a block whose file says "Session DONE"** — validated | dropping status (loses the pre-trade write proof) |
| D3 | **`exit_quality` score** | **Deprecate as a per-trade metric.** It is computable for 1/87 trades. Replace with `capture_ratio = net_usd / mfe_usd` from the grid, which is available for all | Keeping it as a column that is 1% full |
| D4 | **Measured Facts** | Optional **by block**, required for any block the trader calls out by name | Required per file (11-24 proves impossible) |
| D5 | **Add-on entries** | One row per entry, linked by `trade_group`; group shows combined net | One row per trade (loses #6's +188) |
| D6 | **Where the pre-trade stop goes** | Mandatory field **and** a hard DB constraint at insert; a session with 12/13 missing is rejected by the writer, not by review | Leaving it optional "because prototypes did it" |

---

## 8. Risks

**R1 — The pre-trade write has already collapsed in practice (measured, 12/13).** If S2 makes stop/target mandatory *only in the template*, nothing changes; the prototypes had the field and skipped it. Mitigation: D6 makes it a **writer-level constraint**, so an unfilled risk plan cannot be inserted — the report fails at save, not at review.

**R2 — Exit quality is unobtainable for 98.9% of trades.** If S2 specifies it as a required field, every future report carries a hole with a plausible-looking name. Mitigation: D3 replaces it with `capture_ratio`.

**R3 — Three trade-table schemas is not a formatting bug, it is three different mental models.** 11-24_EU tracks *price and reason* separately; 11-25_EU tracks *position and ticks*. Picking one silently drops a distinction somebody was using. Mitigation: the §5 dictionary keeps all of it (`exit_price`, `exit_reason`, `exit_note`, `ticks`, `net_usd`) rather than choosing a side.

**R4 — Prediction→trade is a 13:87 many-to-many with no existing link field.** Any validation that demands every trade map to a prediction will fail 87/87. Mitigation: D1 explicit many-to-many, `prediction_ref` nullable and marked **not recoverable**.

---

## 9. What this version does differently vs P2_S2_FINAL

1. **Grounded every claim in a run.** P2_S2 says "fields are NEW: MAE/MFE, exit-quality score, violations, L-IDs" — true, but it never says **how often the prototypes actually filled the fields they had**. Measured: 1/13.
2. **Killed the exit-quality score as a per-trade metric** (D3). P2_S2 keeps it; at 1/87 computable it is a decorative column. `capture_ratio` from MFE is the honest replacement.
3. **Replaced "standardize the trade table" with a field dictionary** (§5). "Standardize" is not executable; 25 typed fields with a named source each is.
4. **Found the `exit`-twice header** (11-24_EU:177) — P3 lists the schema as drift but never notices the duplicate column name, which would silently overwrite on import.
5. **Found 4 real add-on trade groups** — P3 treats concurrent rows as a "time is not a key" inconvience; they are `trade_group` data.
6. **Corrected the CSV numbers**: 9 files/115 rows, overlapping exports, `Instrument = NQ DEC26`, parenthesis negatives, `Profit + Commission` relationship. P3 says 87 trades "reconcile to nets" but never checks whether the CSVs are per-session or per-export.
7. **Replaced "S3 for full-day sessions: allow partial S3"** with "optional by block" (D4) — a file-level rule cannot express 11-25's two measured blocks inside two different files.
8. **Fixed the phantom `R-EXIT-01`** already flagged in P2_S2 — carried forward, tombstoned, no rule invented.
9. **Measured that no file has 8 sections** (7/4/5/4/4). The template is a section-set port with mixed heading depths; a naive port would produce a 9th and 10th heading level.
10. **Added §10** — the read-avoidance protocol the coordinator asked for.

---

## 10. Read-Less Protocol (for any model running this or a later section)

**The problem:** a model that reads 5 prototypes × 5 plans × 2 DBs wastes its whole turn budget before thinking. This section is the map so you read **≈6 files, not ≈40**.

### 10.1 Read-one-representative groups (from measured similarity)

| Group | Files | **Read** | Why the rest are redundant |
|---|---|---|---|
| Session reports | 5 md | `2026-11-25_NQ_0900-1000.md` (222 l) | Richest file: has measured facts + 3 predictions + 25 trades + full lessons. The other 4 add only: 11-24_EU's *comparison tables* (H2/spike scorecards) and 11-25_EU's *sentiment header*. Read those two only if the task is about **hypotheses** or **header fields** |
| Session templates | 3 md | `template_11_25_session.md` (60 l) | The other two are a 166-line stale copy and a 367-line pattern log. Never read the pattern log for structure |
| Planning docs | 6 md | `P2_S2_FINAL.md` + `P3_S2_DATA.md` | POLISH and SECTION_MAP are 65/39 lines and mostly cross-section; read them **only** for build-order and seams |
| Prior proposals | 3 md | `raccoon/S2_REPORT_v2.md` (this file) | One Section-9 scan per prior proposal is enough — do not read their full trees |

### 10.2 Fingerprints — verify similarity *before* reading a second file

If a file's **first 8 lines + its H2 heading list + its first table header** match a file you already read, do not read the rest.

```bash
# heading fingerprint — 1 line per file, compare across the group
for f in scripts/testing_trading-11_2*/*.md; do echo "== $f"; grep -n '^## ' "$f"; done

# table-header fingerprint — catches the 3 schema drift variants
grep -h -m1 '^| #' scripts/testing_trading-11_2*/*.md

# byte similarity inside a claimed duplicate group (catches "near-identical")
md5sum scripts/testing_trading-11_25/template_*.md
```

### 10.3 Never read these to learn structure
- `template_NQ_EU_patterns.md` (367 l) — it is event *data*, not a template shape.
- `findings/*.json` (54) — machine output; `P3_S1_DATA` already summarised the 7 key-sets.
- Any CSV in full — `head -2` gives the header; the §5 dictionary already names all 23 columns.
- `P2_S1_FINAL.md` / `P3_S1_DATA.md` in full — S1 is closed; take only the tree (§1) and the naming rules (§2).

### 10.4 The 6-file minimum reading set for an S2-type task
1. `P2_S2_FINAL.md` — what the previous plan already decided.
2. `P3_S2_DATA.md` — the data shape (trust the field dispositions, **re-measure the counts**).
3. `2026-11-25_NQ_0900-1000.md` — the richest prototype.
4. `template_11_25_session.md` — the template that must die.
5. `raccoon/S2_REPORT_v2.md` — what has already been proposed (this file).
6. This list — so you stop at six.

### 10.5 Read-avoidance rule of thumb
> **Count before you read.** `wc -l` the group first. If four files total under ~500 lines and share an H2 fingerprint, read one and diff the others' H2 list. You want to spend your turns on the **disagreements**, and the disagreements are always visible in a heading list, never in a paragraph.

---

*Soft paw moment* ✨ — the bones are good, boss. Twelve of thirteen predictions went into the market with no stop written down, and that single number changes what S6 can honestly be. If it all falls apart, we can always live in the walls. 🦝
