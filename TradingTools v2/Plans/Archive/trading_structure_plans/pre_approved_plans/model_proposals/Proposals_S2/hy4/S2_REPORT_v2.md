# hy4 S2 Proposal — NEW REPORT v2

> **Author:** hy4-flash (opencode worker, `opencode/hy4-flash-free`)
> **Date:** 2026-12-06
> **Section:** S2 NEW REPORT — the five axes the first three proposals did not design (lifecycle, yield, feedback loop, identity, omission)
> **Basis:** exactly the 8 files named in the dispatch + the §5 grep recipes. Ban lists A (raccoon), B (tinsel-alpha), C (seaglass-alpha) are adopted as owned; **nothing here re-proposes an item from any of them**. Every figure has its command in §6.
> **Rule:** plans only — no file moved, no DB written (all DuckDB connections `read_only=True`), no CSV read in full, no findings JSON / S1 plan / other prototype read.

**Thesis.** raccoon designed the *sections*, tinsel designed the *fields*, seaglass designed the *container*. All three designed the artifact. None designed the **loop around it**: the moments that must be touched, what it costs to produce, whether it actually closes the prediction→lesson feedback loop, what identity it asserts, or what it omits. Those are questions N–R, and each is measurable.

---

## 1. The 8 sections / the report unit — names adopted; new producer-moment and yield tags

Section names, contents, stays-out, grain and order are **adopted verbatim** from raccoon §1, tinsel §1, seaglass §1–1.3. They are not re-argued (ban A.1, B's call-field replacement, C's day-grain container and reading order). The new column is **when the trader must touch the section** and **what happens if they do not** — a lifecycle axis, not a formatting or authorship axis.

| # | Section (name adopted) | Producer moment — NEW | If the moment is skipped — NEW |
|---|---|---|---|
| 1 | Header | pre-session, script-rendered from ledger | block opens with `predecessor_unknown`; the opening gate fails closed |
| 2 | Active Lessons | pre-session, script selects carried set from `lesson` rows | no carry-over: the loop in §7-D16 loses its input silently |
| 3 | Measured Facts | prep read, before the first entry; script stamps the read | `prep_read=false`; no prediction in this block may link a premise fact |
| 4 | Predictions | pre-entry, while the decision is live | block is `claimless` — it is excluded from every yield and feedback metric, not back-filled |
| 5 | Trades | block close, script from grid CSV | block net is NULL; `session_ledger` and `day_rollup` stop at the previous block |
| 6 | Trade Review | block close, human | prices still render; no reason is manufactured by the script |
| 7 | Signs Missed | post-close, script candidate list + human read | first section to drop (its content is re-derivable) |
| 8 | Lessons | post-close / next pre-session, human | recurrence counter has no new observation; the escalation gate cannot fire |

**Measured lifecycle completeness (N):** 4 of 5 blocks carry a prep artifact (2 Measured Facts + 2 Local events), a `**Time:**` stamp (13/13 predictions), an outcome line (1/3/2/3/1 per file) and a post artifact (4 "Rules to drill next" + 1 "Lessons"). The 11-25_EU block has **no prep artifact and only 1 of 4 outcomes** — 1/5 blocks was touched at fewer than 4 moments. No prototype has a durable slot for a skipped moment.

---

## 2. What the prototypes add/change — four new observations (adopted items excluded)

Raccoon §2, tinsel §2 and seaglass §2 are adopted. These four are measured here and are in none of them:

1. **The scenario table is write-only.** 30 `A/B/C` scenario rows were written; **0 of the 10 outcome lines** name a scenario, and only 2 scenario rows even contain a firing word (`fires`/`triggered`) in the *trigger* column. The trader wrote a conditional plan and never recorded which branch was taken — so the branch cannot be scored. (Not tinsel's `call_*` replacement, which is about the call itself.)
2. **"Rules to drill next" is a terminal line, not a tracked item.** It appears in 4/5 files (and a 5th restatement at `11-25_EU:155`); nothing records whether the drilled rule was applied in the *next* session. This is the open half of the feedback loop (§7-D16).
3. **The report has two identities and the DB has a third.** Report headers say `NQ`; grids say `NQ DEC26` (adopted from ban A — not re-discovered here); the bar DB's `instrument` column is bare `NQ` for all 22,984 rows. See §7-D17.
4. **Two same-named DB copies with different contents.** `data/replaydata.duckdb` has **0** user tables; `TradingTools/data/replaydata.duckdb` has **18**. A reader who opens the wrong one gets an empty catalog, not an error. (Q)

---

## 3. What dies — only NEW deaths (raccoon/tinsel/seaglass §3 adopted, not repeated)

### 3a. Content-level

| Dies | Why | Measured |
|---|---|---|
| The 30 A/B/C scenario rows as an unscored artifact | A conditional plan that records no chosen branch is a cost with no learning output | `grep -h '^| \*\*[ABC] —' … \| wc -l` = **30**; outcome lines naming a scenario = **0** (§6-O2) |
| The "Rules to drill next" prose line *as a terminal write* | It is the loop's output with no return edge; replace with a `drill` row carrying `verified_next_session` | 4/5 files + 1 restatement (§6-P1) |
| A hand-typed moment with no "skipped" state | A missing moment is currently indistinguishable from a moment that did not apply | 1/5 blocks missing prep and 3/4 outcomes (§6-N1) |

### 3b. File-level

| Dies | Why |
|---|---|
| The unqualified report filename date+window as the whole identity | It asserts the window but not the contract or source DB; a rollover leaves the name unchanged and the data different (§7-D17) |
| Nothing else — raccoon's 4-doc split, tinsel's template mining and seaglass's block-per-file naming are adopted as-is | no additional file dies |

### 3c. Data-quality

| Normalized / killed | Measured |
|---|---|
| `instrument='NQ'` as a complete identity | 22,984 rows, one value `NQ`, max bucket `2026-11-27 18:15` — no contract, no source path (§6-Q2) |
| Local `data/replaydata.duckdb` as a readable source | 0 user tables (§6-Q1) |
| Absence of a close-out reason | 0/5 files state why trading stopped, how long the trader was flat, or their state (§6-R1) |

---

## 4. Migration order with gates

Steps 1–3 are raccoon §4.1–3 + tinsel §4.4–6 + seaglass §4.4–5, adopted. **New: 4–8.** Every gate is a query/command returning 0 rows or an exact count.

| # | Step | Gate (must return 0 rows / exact count) |
|---|---|---|
| 1 | Freeze 8 sections + trade schema + field dictionary (adopted) | 87 rows parse; every field has a source or `NOT-RECOVERABLE` |
| 2 | Prediction link, ref table, ledger, `as_of_utc` (adopted) | the four adopted gates return 0 |
| 3 | Day grain + provenance triple (adopted) | 5 files → 2 day ids; no orphan |
| **4** | **`launch_session.py`** creates the block skeleton with 4 moment slots (`prep`,`pre_entry`,`close`,`post`); a slot is `touched` only when it carries a non-empty value from its designated actor | `select count(*) from lifecycle_slot where touched_utc is not null and body is null` → **0**; on the corpus, 4/5 blocks map to 4 touched moments and 1 maps to 2 (§6-N1) |
| **5** | **Yield budget**: derive `section_yield` from the rendered file; cut any section whose lines-per-decision exceeds the cap | `select count(*) from section_yield where lines_per_decision > 40` → 0. Today: Predictions 480/10 = **48** and Session Summary 92/0 = unbounded → **2 rows fail** (§6-O1) |
| **6** | **Scenario branch recording + recurrence escalation** | `select count(*) from prediction where outcome_verdict is not null and scenario_selected is null` → 0 (today 10); `select count(*) from lesson where recurrence_count >= 3 and escalation_state='open'` → 0 (today 2, §6-P1) |
| **7** | **Instrument identity + single source DB** | `select count(*) from session_header where identity_key is null or source_db_path is null` → 0; `select count(*) from (select db_path, count(*) t from duckdb_tables group by 1) where t=0` → 0 (today 1, §6-Q1) |
| **8** | **Close-out capture** (stop reason, flat interval, state note) | `select count(*) from block where stop_reason is null` → 0; today **5** (§6-R1) |

**Ordering constraint:** gate 4 precedes 5 — the yield measure is only meaningful once every moment has a slot; a skipped slot must be *visible* as 0 lines, not invisible as a missing heading.

---

## 5. Field dictionary — YOUR DELTAS ONLY

raccoon's 25 fields, tinsel's 12 and seaglass's 9 stand. `†` = new. None of these columns exists in any of the three proposals.

| Table | Field | Type | Source | Req | Why it is not already covered |
|---|---|---|---|---|---|
| `lifecycle_slot†` | `block_id`, `moment` enum `prep\|pre_entry\|close\|post`, `touched_utc`, `touched_by` enum `script\|human`, `body`, `skipped_reason` | mixed | `launch_session.py` + actor | Y | raccoon's dictionary has *fields*; seaglass's `annotation` has *author + render_hash*; neither has the four session moments or an explicit skip state |
| `prediction` | `scenario_selected†` enum `A\|B\|C\|none`, `scenario_actual†` text | human, at outcome | N | tinsel owns the *call* fields; no proposal records which branch of the written A/B/C plan was actually taken (0/10 outcomes do) |
| `lesson` | `recurrence_count†` int, `first_seen_date†`, `last_seen_date†`, `escalation_state†` enum `open\|blocking\|resolved`, `escalated_at_utc†` | derived + human | Y for carried lessons | raccoon owns L-ID + one-line; tinsel owns premise; seaglass owns write-once dedup — none counts *how many sessions a lesson failed to take* |
| `session_header` | `identity_key†` text `YYYY-MM-DD_<INSTR>_<CONTRACT>`, `instrument_contract†` text, `source_db_path†`, `source_db_sha†`, `rollover_of†` FK | script | Y | raccoon's `instrument` normalizes the grid to `NQ`; this is the *asserted* identity plus the artifact it came from, and the rollover edge |
| `block_close†` | `stop_reason†` enum `target\|flat_before_event\|risk_limit\|tilt\|time\|other`, `flat_start_utc†`, `flat_end_utc†`, `state_note†` text | human, at close | Y (nullable + `not_applicable`) | R's omission: 0/5 files carry any of these; tinsel's `as_of_utc` is a clock, not a reason or a state |
| `section_yield†` | `section`, `lines`, `decision_lines`, `lines_per_decision`, `scored_outcomes` | derived view | renderer | — | seaglass measures line mass and dedup once; this is a standing per-render *ratio* used by the cut gate, not a one-off census |

**Explicitly not changed:** all ban-A dictionary items (25 fields, `capture_ratio`, `exit_quality` deprecation, D1/D2/D4/D5, R1–R4, read-less protocol), all ban-B fields, and all ban-C fields/constraints. Restating any of them would be the failure condition.

---

## 6. Measurements — every number with its exact command

All commands run from `E:/1TradingApp` unless a `cd` is shown. Prototype commands run from `TradingTools/miniend/scripts`.

| # | Command | Result |
|---|---|---|
| **N1** | `cd "TradingTools/miniend/scripts" && grep -n '^\*\*Time:' testing_trading-11_2*/2026*.md` | 13 `**Time:**` stamps: 1 / 3 / 2 / 3 / 4 per file — one per prediction |
| **N2** | `for f in testing_trading-11_2*/2026*.md; do printf "%-38s time=%s outcome=%s preds=%s tu=%s drill=%s lessons=%s\n" "${f##*/}" "$(grep -c '^\*\*Time:' "$f")" "$(grep -ci '^\s*[-*]*\s*\*\*Outcome' "$f")" "$(grep -c '^### Prediction' "$f")" "$(grep -ci 'what happened so far' "$f")" "$(grep -ci 'rules to drill' "$f")" "$(grep -ci '^## .*lesson' "$f")"; done` | outcome 1/3/2/3/**1**; "what happened" 1/1/1/1/**0**; "rules to drill" 1/1/1/1/**0**; Lessons 0/0/0/0/**1** → 4/5 blocks have all four moments, 11-25_EU has prep+pred only |
| **N3** | `for f in testing_trading-11_2*/2026*.md; do grep '^## ' "$f" \| grep -c 'Local events\|measured facts'; done` | prep artifact present in 4/5 (2 Local events + 2 Measured Facts; 11-25_EU lacks both) |
| **O1** | `for f in testing_trading-11_2*/2026*.md; do printf "%-38s " "${f##*/}"; awk '/^## /{if(h!="")printf "%s=%d ", h, NR-s; h=$0; s=NR} END{if(h!="")printf "%s=%d", h, NR-s+1; print ""}' "$f"; done` | section spans: Predictions 40+126+81+118+115 = **480**; Trades 29+20+29+35+17 = **130**; Summary 22+19+21+21+9 = **92**; Facts 18+15 = 33; Local 12+14 = 26; review/patterns 18+23+8 = 49; Live 8; Direction log 9. Total **954** lines. `954/13 = 73.4` lines/pred; `954/87 = 10.97` lines/trade; `954/10 = 95.4` lines/scored-outcome; Predictions `480/10 = 48` lines per scored outcome |
| **O2** | `grep -h '^| \*\*[ABC] —' testing_trading-11_2*/2026*.md \| wc -l`; `grep -hi '^\s*[-*]*\s*\*\*Outcome' testing_trading-11_2*/2026*.md \| grep -ic 'scenario'`; `grep -hi '^| \*\*[ABC] —' … \| grep -icE 'fires\|fired\|happened\|took\|triggered'` | scenario rows **30**; outcome lines naming a scenario **0**; rows with a firing word in the trigger **2** |
| **O3** | `for f in testing_trading-11_2*/2026*.md; do printf "%s lines=%s trades=%s preds=%s\n" "${f##*/}" "$(wc -l < "$f")" "$(grep -cE '^\| [0-9]+ \|' "$f")" "$(grep -c '^### Prediction' "$f")"; done` (dispatch §5 recipe) | 130/20/1 · 253/10/3 · 182/19/2 · 222/25/3 · 167/13/4 → **954 lines / 87 trades / 13 predictions** |
| **P1** | `for pat in 'first stop = accept the flip' 'size the stop to the section' 'flat is a position'; do printf "%-34s files=" "$pat"; grep -il "$pat" testing_trading-11_2*/2026*.md \| wc -l; printf "%-34s lines=" "$pat"; grep -ih "$pat" testing_trading-11_2*/2026*.md \| wc -l; done` + `grep -n '2\. \*\*First stop' …` | first-stop: **5 files / 6 lines**, of which the verbatim standing rule is in **4 files**; size-the-stop: **3 files / 6 lines**; flat-is-a-position: **4 files / 14 lines**. 0 of these carries a resolution state |
| **P2** | `grep -ih '^\s*[-*]*\s*\*\*Outcome' testing_trading-11_2*/2026*.md \| wc -l` | **10** outcome lines for 13 predictions; 0 outcome lines record which recurring lesson was applied |
| **Q1** | `find . -iname "replaydata*.duckdb" -o -iname "global_processed*.duckdb"` | `./data/replaydata.duckdb` · `./TradingTools/data/global_processed.duckdb` · `./TradingTools/data/replaydata.duckdb` (two same-named replay copies) |
| **Q2** | `"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb; [print(p, duckdb.connect(p, read_only=True).execute(\"SELECT table_name FROM information_schema.tables WHERE table_schema NOT IN ('information_schema','pg_catalog')\").fetchall()) for p in ['data/replaydata.duckdb','TradingTools/data/replaydata.duckdb']]"` | first copy **[]** (0 user tables); second copy **18** objects including `bars_1min` view + `bars_1min_raw` |
| **Q3** | same python, `read_only=True`: `SELECT instrument, max(bucket), count(*) FROM bars_1min GROUP BY 1`; then `SELECT CAST(bucket AS DATE) d, count(*) FROM bars_1min WHERE instrument='NQ' GROUP BY 1 ORDER BY 1` | one instrument `NQ`, max bucket **2026-11-27 18:15**, **22,984** rows; dates span 2026-07-30 → 2026-11-27; 11-24 = **1,086** bars, 11-25 = **1,082** bars. Three dates have 300 bars each (rollover-shaped days) |
| **Q4** | `cd "TradingTools/miniend/scripts" && for f in testing_trading-11_25/*.csv; do printf "%s : " "${f##*/}"; head -2 "$f" \| tail -1 \| cut -d, -f2; done` | all **6** exports: `NQ DEC26` (adopted from ban A; not claimed as new) |
| **R1** | `grep -incE 'fatigue\|tilt\|emotion\|tired\|state of mind\|stopped trading\|why stop\|time flat\|flat for [0-9]\|break taken\|took a break' testing_trading-11_2*/2026*.md` | **0 / 0 / 0 / 0 / 0** — no file records a stop reason, flat duration or trader state |

**Note:** the dispatch's §5 `duckdb -c` CLI recipe returned `command not found` in this environment; the table/count queries above use the hermes venv's `duckdb` 1.5.5 Python module with `read_only=True`. No DB was written.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative (and why) |
|---|---|---|---|
| **D14** | Who produces the report | A **script launches the session** and creates 4 moment slots; the trader touches exactly 4 points (prep read, pre-entry call, close outcome, post lesson). A skipped slot is stored with `skipped_reason`, never fabricated | A better template. The corpus already had every field in a template and 1/5 blocks still missed two moments (N2); a template cannot observe a skip |
| **D15** | Yield budget | Derive `section_yield` per render; cap lines-per-scored-outcome at 40; first cuts are the 30 unscored scenario rows and the untracked drill line | Keep every section and add fields. 480 prediction lines produce 10 scored outcomes (O1) — adding fields raises the numerator without raising the denominator |
| **D16** | Recurring unmet lesson | `recurrence_count >= 3` across ≥2 files with no `resolved` state promotes the lesson to `blocking`; it must be explicitly resolved before the next session opens. Gate 6 enforces it | Rewrite the lesson text each time. The text already recurs (P1: 6 first-stop lines / 6 size-the-stop lines) — rephrasing hides recurrence instead of ending it |
| **D17** | Instrument identity | Assert `identity_key = YYYY-MM-DD_<INSTR>_<CONTRACT>` + `source_db_path` + `source_db_sha`. Contract is fixed at session open; a rollover `DEC26→MAR27` closes the old key and opens a new one | Normalize to bare `NQ`. The DB has only `NQ` for all 22,984 rows (Q3), so a rollover is invisible by construction; the two same-named DB copies make path part of the identity |
| **D18** | What is missing from the report | Add a **3-line close-out**: `stop_reason`, `flat_start→flat_end`, `state_note`. Cost ≈3 lines/session (0.3% of the current 954-line total) | Omit it. 0/5 files record why the trader stopped or how long they were flat (R1), so every "why did I stop here?" review is reconstructed from hindsight |

---

## 8. Risks

**Load-bearing — the lifecycle slots can be stamped into meaninglessness.** A script that marks a slot `touched` merely because it was opened reproduces the diary problem: the flags look like evidence while carrying no write. Mitigation is structural, not procedural: a slot is `touched` only if it holds a non-empty value written by its designated actor (`script` for prep/close, `human` for pre-entry/post), and gate 4 checks `body is not null`, not `touched_utc is not null`. A skipped slot stays visible with a reason.

**Second-order (a)** — `recurrence_count` can flag a lesson that was learned but is still printed in the carried-in set. Mitigation: count *unresolved* sightings and require an explicit `escalation_state='resolved'` transition, not textual absence. **(b)** — `state_note` invites self-judgement ("tilt") that can be gamed; keep it free text and never score it. **(c)** — a contract-bearing `identity_key` breaks if the contract rolls mid-session; rule: contract is fixed at open, a rollover creates a new `day_id` and closes the old one (adopting seaglass's day grain, not redefining it).

---

## 9. What this version does differently — 5 items, 0 overlap with ban lists A / B / C

1. **N — the four-moment session lifecycle and the script that launches it.** *Not* ban A.1 (which grounds the 8 sections by content — mine adds *when each is touched*, not what it contains), *not* ban B's two-axis prediction state (a status model — mine is 4 workflow slots including prep and post), *not* ban C's `annotation`/`render_hash` split (who may write — mine is when a write is owed). New measurement: 4/5 blocks touched all 4 moments; 11-25_EU touched 2. D14 + gate 4.
2. **O — cost per unit of learning, with a cut arithmetic.** *Not* ban C's dedup census (47/187 or the coordinator's 50/191 — a one-time text census) and *not* ban C's reading-order/50.3% line-mass item (a sequence argument). New numbers: `954/87 = 10.97` lines/trade, `954/13 = 73.4` lines/pred, `954/10 = 95.4` lines per scored outcome, `480/10 = 48` lines per prediction outcome, and **30 scenario rows with 0 outcome references**. D15 names the net-negative sections by ratio and gate 5 cuts them.
3. **P — a recurring-unmet-lesson detector with escalation.** *Not* ban A's L-ID dictionary or one-line lessons (a naming scheme), *not* ban B's premise triple (a claim record), *not* ban C's write-once/cite-by-id rule (a dedup rule). New: `recurrence_count`, `first_seen`/`last_seen`, `escalation_state`; measured 6 first-stop lines across 5 files, 6 size-the-stop lines across 3 files, **0** with any resolution state. D16 + gate 6.
4. **Q — the identity the report asserts, and the rollover edge.** *Not* ban A's CSV reality item (which owns `NQ DEC26` as a *parsing* fact — I adopt it as given and ask a different question), *not* ban C's day-grain container (a filing structure). New: two same-named replay DB copies, one with **0** user tables and one with **18**; DB `instrument` is bare `NQ` on 22,984 rows with max bucket `2026-11-27 18:15`; D17's 4-part `identity_key` + rollover semantics + gate 7.
5. **R — the omitted close-out state.** In **none** of the three ban lists. New: 0/5 files contain a stop reason, flat interval or trader-state field; D18 adds a 3-line close-out (≈0.3% of current report mass) and gate 8 makes it non-null. This is the only proposal that argues for adding lines while the others argue for cutting them — the two positions are compatible because the cuts (O) and the addition (R) are in different sections.

**Count: 5 items (N, O, P, Q, R), each verified in §6, each absent from ban lists A, B and C.**

---

## REVIEW

DONE: Full 9-section proposal. Five new axes (N lifecycle, O cost/yield, P feedback-loop recurrence, Q instrument identity, R omitted state), 15 new/changed fields across 6 objects, gates 4–8, decisions D14–D18, and a 5-item §9 with zero ban-list overlap.

WORK: Designed the process around the report (script-launched 4-moment lifecycle with skip states), derived a lines-per-scored-outcome cut arithmetic, specified a recurring-lesson escalation mechanism, defined a 4-part instrument identity with rollover semantics, and argued for a 3-line close-out capture. Numbers grounded with §5 recipes plus read-only DuckDB queries.

DEFERRED: (1) A runnable `launch_session.py` — plans only, no tool was built; (2) a per-claim link from each lesson to the trades it generalised over (tinsel/seaglass own the adjacent fields and I stayed off them); (3) whether `state_note` can be captured without turning the close-out into coaching prose — needs one live session to test; (4) the exact yield cap of 40 lines/scored-outcome is a judgment, not a measured optimum — it is the arithmetic midpoint between today's 48 and a bare trade table.

FILES: `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S2/hy4/S2_REPORT_v2.md`

VERIFIED: §6-N1 `grep -n '^\*\*Time:'` → 13 stamps · N2 per-file outcome/drill/lesson census → 4/5 blocks complete, 11-25_EU partial · O1 `awk` section spans → 480 pred / 130 trade / 92 summary / 954 total lines, 95.4 lines per scored outcome · O2 `grep '^| \*\*[ABC] —'` → 30 scenario rows, 0 outcome references · O3 dispatch §5 recipe → 87 trades / 13 preds · P1 `grep -il/-ih` recurrence → first-stop 5 files/6 lines (4 verbatim rules), size-the-stop 3 files/6 lines, flat-is-a-position 4 files/14 lines · P2 → 10 outcome lines · Q1 `find` → 2 replay DB copies · Q2 `information_schema.tables` via duckdb 1.5.5 `read_only=True` → 0 vs 18 tables · Q3 `bars_1min` → instrument `NQ`, 22,984 rows, max bucket 2026-11-27 18:15, 11-24 1086 / 11-25 1082 bars · Q4 `head -2` on CSVs → 6× `NQ DEC26` · R1 state-term grep → 0/5 files. No DB writes.

UNCERTAIN: (a) the 40-line yield cap is a proposal, not an empirically derived threshold; (b) the 4-moment count treats a file as a block, following seaglass's adopted grain — a finer block split would change 4/5 to a different denominator; (c) the rollover rule assumes the DEC26→MAR27 contract boundary is not already encoded in `session_metadata` (not read — out of the 8-file budget).

NEXT: Hand D14/gate 4 to whoever owns session tooling (the script must exist before any yield gate can be trusted), and D17/gate 7 to the DB owner to pin one canonical `replaydata.duckdb` path before the day-file renderer is built.
