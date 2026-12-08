# Seaglass Alpha S2 Proposal — NEW REPORT v2

> **Author:** seaglass-alpha (opencode worker, `opencode/seaglass-alpha-free`) · **Date:** 2026-12-06
> **Section:** S2 — the 8-section session report design. Third proposal; this one changes the **container**, not the section list.
> **Basis:** exactly the 7 files the dispatch names — `PROPOSAL_FORMAT.md`, `P2_S2_FINAL.md`, `P3_S2_DATA.md`, `raccoon/S2_REPORT_v2.md`, `tinsel-alpha/S2_REPORT_v2.md`, `2026-11-25_NQ_0900-1000.md`, `template_11_25_session.md`. The other four prototypes were touched only with `grep -n '^## '`, `sed -n` table slices and the §5 recipes — never read in full, never `md5`'d into a re-read.
> **Rule:** plans only. No file moved, no DB written, no CSV read in full, `pre_approved_plans/*.md` untouched. Every number below is from a command in §6.
> **Adopted, not re-argued:** the 8 section names and contents (raccoon §1), the 25-field dictionary (raccoon §5), the 12-field delta (tinsel §5), `session_ledger`, `block_id`, `as_of_utc`, the premise triple, the ref namespace, `coexit_group`, `flip_ref`, `stop_kind`, the D1/D3/D6 decisions, R1–R4 and the read-less protocol. Restating any of them here would be the failure condition.

**Thesis.** The 8-section report is not mis-sectioned; it is **mis-containerised and single-author**. Reports are filed per *block* while the trader's unit of account is the *day* (§6-M1/M2), and one document is asked to be both a machine-renderable ledger and a 480-line human notebook (§6-M6). Fix the container (day file, block sections) and split the authorship (spine vs annotation layer) and five of the six open questions H–M stop being open.

---

## 1. The 8 sections / the report unit — name, contents, stays-out

**The one report file is the instrument-day: `session/reports/2026-11-25_NQ.md`.** The block is a section inside it, published as an append-only fragment while live. The corpus's 5 report files become **2** day files (§6-M1).

### 1.1 The three grains — what is stored, what is derived, who writes it

| Grain | Stored | Derived | Writes by | Rows in corpus |
|---|---|---|---|---|
| **day** = (`instrument`,`session_date`) | day header (market/mode/isolation), the day's carried-in lesson set by L-ID, `day_headline` (≤12 words) | day trades, wins, net, PF, peak, give-back, first/last block | header+rollup: script · headline+lesson set: human | 2 |
| **block** = `block_id` | measured facts (with provenance), predictions, trade rows, trade review, signs missed | block net, W/L, PF → `session_ledger` (tinsel D12) | facts/trades/ledger: script · facts-read, predictions, review, signs-read: human | 5 |
| **trade** | prices, times, exit reason; `ticks`/`net` derived (tinsel D11) | net, capture ratio | script (grid CSV) | 87 |

**The aggregation chain is three links, each with a zero-row gate:** `trade.net_usd` → `session_ledger.net` (block) → `day_rollup.net` (day). No number in a header is typed; both header and footer render from the same `day_rollup` row, so the day total has **one source and two renderings** (the header table and the closing line the corpus already writes at `11-25_0900:223`).

### 1.2 Which of the 8 sections live at which grain

The names and contents are raccoon §1 verbatim. The **grain** is new, and it is the answer to H.

| # | Section | Grain | Why that grain |
|---|---|---|---|
| 1 | Header | **day** | `Prior block`/`Day so far` are day-scoped arithmetic; two of them measure across blocks (§6-M5) |
| 2 | Active Lessons | **day** | the carried set is one set per day, not one per block — all 4 files that reprint it reprint the *same* set (§6-M3) |
| 3 | Measured Facts | **block** | a fact is about an event, not a day; 11-24 proves a day can have none (raccoon §2) |
| 4 | Predictions | **block** | written before a specific entry |
| 5 | Trades | **block** (rows), **day** (the rendered table) | the rows belong to the block that placed them; the reader scans them as a day |
| 6 | Trade Review | **block** | reviews the trades of one decision cluster |
| 7 | Signs Missed | **block** | bars not acted on inside one window |
| 8 | Lessons | **block authored, day selected** | see §8-R2 — a day-level *synthesis* is a fiction the corpus does not support; the day selects which block lesson survives |

**Stays out** (adopted, restated only where the grain changes the answer): typed day totals and `Day so far` prose; the per-block summary table; doctrine reprints; blank `___`; `⏳ PENDING` on a closed block; the "pause playback" footer. New: **`on the day` used at block scale** (§6-M2) — `day` becomes a computed field name and is no longer free text.

### 1.3 Section order — derived from the reading task (L)

The file's reader is the trader at **block close** (90 s) and at the **next pre-session** (30 s). The question it must answer in under 30 seconds: *"What did the day net, which rows cost the money, and what is the one change for tomorrow?"* That yields a **loss-first** order, not the prototype's chronology:

`Header (day net + per-block net + headline)` → `Trades` → `Trade Review` → `Signs Missed` → `Predictions` → `Measured Facts` → `Active Lessons` → `Lessons`

The prototypes order by *when the author worked* (facts, then predictions, then the trades as an appendix). The reader orders by *what is controlled*: money, then error, then evidence, then intent. Predictions move from §4 to §5 because a prediction is only readable against the trade it produced — and it is the section that must never be dropped (it is 50% of the file's mass, §6-M6, and the only content no script can regenerate).

**Dropped first if the trader stops reading: Signs Missed.** It is 0/5 in the corpus, its content is re-derivable from bars on demand, and it is a post-hoc candidate list — the only section whose absence costs no measurement. Second to drop: Measured Facts (already optional-by-block per raccoon D4).

---

## 2. What the prototypes add/change (keep, don't redo)

Raccoon §2 and tinsel §2 are adopted. Four things are in the files and in no plan:

1. **The day level already exists, adrift.** It appears once as a header line (`Day so far … +$3,664.88`, `11-25_0900:6`), once as an italic footer (`day total: +$5,335.88`, `:223`), and never as a document. The author was already doing day arithmetic; the container gives it no home. That is why the fix is a container, not a new section.
2. **The closing sentence is the best-designed artefact in the corpus.** `:223` carries day total + block result + the one market fact + the one behaviour fact in one line. It is what a 30-second read looks like. Promote its *job* to `day_headline`; keep the sentence as its rendering.
3. **A numeric threshold enters the report exactly once, in Measured Facts, and everything downstream cites it by memory.** The `Read:` paragraph at `11-25_0900:46` is the only text that turns a fact into an instruction, and it is prose. The facts layer is therefore the report's only *numeric anchor* — which is why its missing provenance (§4, J) is a design defect, not a documentation gap.
4. **The prediction block is the live surface, and it is the only part of the file that must be written while a position is open.** Everything else can be rendered after the fact. Any design that makes the report a single generated document breaks exactly this part — hence the two-layer split in §5.

---

## 3. What dies — content / files / data-quality

### 3a. Content-level (new deaths only; raccoon §3a and tinsel §3a adopted and not repeated)

| Dies | Why | Measured |
|---|---|---|
| **A predecessor cited by a window that resolves to no stored block** (`07:00–08:00 block` at `11-24_EU:4`; `07:49–09:00 block` at `11-24_0900:4`) | a handoff to a record that does not exist cannot be verified or falsified | 2 of 4 handoff claims cite a window matching no file's declared window (§6-M5) |
| **`on the day` as free text** | the phrase names two numbers 2.19× apart in the same corpus | `11-25_EU:157` `+$2,432.92 on the day` vs `11-25_0900:223` `day total +$5,335.88` (§6-M2) |
| **The day total as a stored number in a block file** | one number, three renderings, three places to disagree | day total declared on 1 of 2 days, inside a block file's footer (§6-M1) |
| **Measured-fact rows with no denominator** | a percentage whose population is unstated is not a fact | 3 of 15 rows carry no denominator (§6-M4) |
| **A fact with no date range or source** — as a *citable* fact | it cannot be reproduced, so it cannot be a premise | 0 of 15 rows carry either (§6-M4) |
| **A section-order inherited from the author's workflow** | the reader's order is control-first, not chronology-first | §1.3 |

### 3b. File-level

| Dies | Why |
|---|---|
| **Block-per-file naming** (`2026-11-25_NQ_0900-1000.md`) | the third thing after raccoon's 4-doc split and tinsel's template mining: the *filename convention*. Block files are fragments, not reports; the day file is the report. 5 report files → 2 (§6-M1) |
| raccoon §3b (4-doc split, "follow the 11_24 structure", pattern log → `reference/`) — adopted as-is | no new file dies beyond the naming convention |
| tinsel §3b (mine `template_NQ_EU_session.md` for `notes`/MFE before retiring) — adopted as-is | — |

### 3c. Data-quality (measured here; raccoon §3c and tinsel §3c adopted)

| Normalized / killed | Measured |
|---|---|
| 187 of 719 non-blank lines are repeat copies of a line another file already contains | 47 texts appear in ≥2 of the 5 files, occupying 234 lines (§6-M3) |
| The facts table silently mixes sample populations | `0800` table mixes n=17 (bar facts), n=15 (shape), n=5 (peak position) in 9 rows; `0900` mixes 17/16/21/10/5 in 6 rows (§6-M4) |
| p-values with no test and no null | 3 of 15 rows carry `p=`; none names the test (§6-M4) |
| Hand-typed block→day arithmetic that happens to be right today | 2/2 numeric handoffs verify exactly, PF included (`1.3578 → 1.36`) — right by care, not by construction (§6-M5) |
| A day's net is stated in 1 of 2 days, and the block's net was called "the day" | 11-24 day = +$4,950.20 stated nowhere; 11-25 day = +$5,335.88 stated once (§6-M1/M2) |

---

## 4. Migration order with gates

Steps 1–3 are raccoon §4's and tinsel §4's (frozen section set, dictionary, prediction link, ref table, ledger, `as_of_utc`), restated only to place the new gates. **New: 4, 5, 6, 7.**

| # | Step | Gate (a query or a diff that must return 0 rows) |
|---|---|---|
| 1 | Freeze the 8 sections + trade schema (raccoon §4.1–2) | 87 rows parse; no file needs a 9th section |
| 2 | Field dictionary = raccoon 25 + tinsel 12 + **§5 here** | every field has a source or `NOT-RECOVERABLE` |
| 3 | Prediction→trade link + ref namespaces + `session_ledger` + `as_of_utc` (raccoon D1, tinsel §4.4–6) | the four tinsel gates return 0 |
| **4** | **Introduce `day_id`; map every block to exactly one day** | `select count(*) from block b left join day d using(day_id) where d.day_id is null` → 0; and the 5 prototype files map to **2** day ids with no orphan |
| **5** | **`day_rollup` = `sum(session_ledger.net)`; header and footer render from it** | 11-25: `2432.92+1231.96+1671.00 = 5335.88` (0.00 diff); 11-24: `5513.40−563.20 = 4950.20` (0.00 diff). Re-render idempotent: second render → empty diff |
| **6** | **Split every line of the 5 prototypes into `spine` \| `annotation` \| `reference`** | every one of the 954 lines classifies; the unclassified list is empty or explicitly `DEAD-SCAFFOLD`. The 47 repeated texts land in `reference` (0 duplicates left in the two day files) |
| **7** | **Fact-provenance gate** — each fact row carries n, date range, source ref | `select count(*) from measured_fact where n_den is null or sample_start is null or source_ref is null` → 0 rows *or* every such row is `fact_status='unverified'` (today: 15/15 would be `unverified` on date range and source, §6-M4) |
| 8 | Hand the frozen template + gates to S1 migration | all gates green on both rebuilt day files |

**Ordering constraint nobody has stated:** step 6 must run **before** the template is generated (tinsel §4.7), because until the corpus is split into spine/annotation the generator cannot know which lines it is allowed to overwrite. A generator built first will silently eat the prediction prose.

---

## 5. Field dictionary — YOUR DELTAS ONLY

raccoon's 25 fields and tinsel's 12 stand. **New objects: 3. New/changed fields: 9. New constraints: 2.** `†` = new.

| Table | Field | Type | Source | Req | Why it is not already covered |
|---|---|---|---|---|---|
| `day†` | `day_id` | text `YYYY-MM-DD_INSTR` | filename | Y | neither proposal has a day row; `block_id` (tinsel) is one grain too low |
| | `day_headline†` | text ≤12 words | human, at day close | N | the corpus writes it inside an italic footer (`11-25_0900:223`); it needs a field or it does not survive rendering |
| `day_rollup†` | `day_id`, `blocks`, `trades`, `wins`, `net`, `pf`, `peak`, `give_back`, `first_block`, `last_block`, `as_of_block` | derived view | `session_ledger` | — | `session_ledger` is block grain; **one row per day** is not expressible in it. This is the only object the header and footer may render from |
| `measured_fact` | `n_num†`/`n_den†` | int | the query's population | Y | `value` is text; nothing forces the population to exist (§6-M4: 3/15 lack one) |
| | `sample_start†`/`sample_end†` | date | the query's window | Y | the facts span 14–17 sessions; 0/15 states which 14–17 (§6-M4) |
| | `source_ref†` | text (query id or artifact path + hash) | the query | Y | `as_of_utc` says *when* it was read, not *what* produced it; 0/15 today |
| | `fact_status†` | enum `reproduced\|unverified` | derived from the three above | Y | J's open question — what happens to an unreproducible fact. Answer: it renders, flagged, and is not premise-linkable |
| `annotation†` | `annotation_id`, `block_ref`, `section` (1 of the 8), `author` enum `human\|script`, `body_md`, `created_utc`, `render_hash` | mixed | the live write | — | the two-layer split (M). tinsel timestamps *predictions*; this timestamps any authored cell, so `render` can never overwrite a human one |
| `report_file†` | `report_id`, `day_id`, `path`, `rendered_at`, `render_hash`, `fragment_set[]` | mixed | renderer | Y | "which file is the report" is currently a naming convention; it becomes a row |

**Changed constraints (no new column):**

1. `session_header.prior_block_ref` (tinsel) must be `NOT NULL` **or** explicitly `NO_PREDECESSOR`. A reference must resolve to a `block` row; a window string is not a reference (§6-M5 kills 2 of 4 handoffs).
2. `day_rollup.net` is the **only** writable day total; any footer/header number must equal it (gate 5).

**Not changed, deliberately:** `as_of_utc` (tinsel — I add only the sample/source triple around it), `ticks`/`net_usd`, `exit_reason`, `capture_ratio`, `coexit_group`, `flip_ref`, `stop_kind`, `premise*`, the `ref` table, `qty`, `entry_kind`, `session_ledger`.

---

## 6. Measurements — command and result for every number above

Run from `TradingTools/miniend/scripts` unless noted.

| # | Command | Result |
|---|---|---|
| **M1** | `for f in testing_trading-11_2*/2026*.md; do printf "%-42s " "$(basename $f)"; awk -F'\|' '/^\| *[0-9]+ *\|/ {v=""; for(i=NF;i>=1;i--){t=$i; gsub(/[,$+* ]/,"",t); gsub(/−/,"-",t); if(t!=""){v=t; break}} if(v ~ /^-?[0-9]+\.[0-9]+$/) {s+=v; n++}} END{printf "rows=%d sum=%.2f\n", n, s}' "$f"; done` | 11-24_EU 10 / +5513.40 · 11-24_0900 20 / −563.20 · **day 11-24 = +4950.20 (printed nowhere)** · 11-25_EU 13 / +2432.92 · 0800 19 / +1231.96 · 0900 25 / +1671.00 · **day 11-25 = +5335.88** (printed once, `:223`). **5 files / 2 days / 5 blocks.** |
| **M2** | `grep -n 'on the day\|day total\|Day so far\|Prior block' testing_trading-11_2*/2026*.md` | `on the day` at `11-25_EU:157` = **+$2,432.92** (a block); `day total` at `11-25_0900:223` = **+$5,335.88** (the day). Ratio **2.19×**. `Day so far` 1 line, `day total` 1 line → **1 of 2 days declares a day result** |
| **M3** | `awk 'FNR==1{f++} {if($0 !~ /^[[:space:]]*$/) print $0 "\t" FILENAME}' testing_trading-11_2*/2026*.md > out; awk -F'\t' '{c[$1]++; f[$1]=f[$1]" "$2} END{for(k in c){nn=0; delete s; n=split(f[k],a," "); for(i=1;i<=n;i++){if(a[i]!="" && !(a[i] in s)){s[a[i]]=1; nn++}} if(nn>=2){lines+=c[k]; nk++}} printf "texts=%d lines=%d\n", nk, lines}' out` | **954 lines / 719 non-blank / 528 distinct texts** · **47 texts appear in ≥2 files, occupying 234 lines** → **187 redundant copies (26% of non-blank lines)**. Top offenders: `---|---`×5, `\| Scenario \| Trigger \| Action \|`×5, the 7-row doctrine table + numbered rules ×4 (§2's `sort \| uniq -c \| sort -rn \| head -40`) |
| **M4** | `sed -n '35,48p' testing_trading-11_25/2026-11-25_NQ_0800-0900.md` and `sed -n '35,46p' …0900-1000.md`, then `grep -c '^\| [A-Z]'` and `grep -cE '/[0-9]\|sessions'`; `grep -n 'p=' <both files>` | **15 fact rows** (9 + 6). Denominator or `(N sessions)`: **12/15**. No denominator: **3/15** (both Shape rows, Consumption). `p=` on **3/15** rows, test unnamed. **Date range: 0/15. Source artifact: 0/15.** Populations inside one table: 0800 = {17, 15, 5}; 0900 = {17, 16, 21, 10, 5} |
| **M5** | `sed -n '1,8p'` on each 11-24 file + `grep -n 'Prior block\|Day so far'` + PF recompute from `sed -n '136,160p' 0800` | **4/5 headers claim a predecessor** (11-25_EU correctly claims none). **2 carry numbers → 2/2 verify**: 0800 says prior = EU 13 trades / +2432.92 / 10W-3L, and EU's own summary says exactly that; 0900 says 19 / +1231.96 / 13W-6L / PF 1.36 and the 0800 rows give **19 / +1231.96 / 13W-6L / gross-win 4677.92 ÷ gross-loss 3445.96 = 1.3578 → 1.36**. **2 cite a window matching no file's declared window** (`07:00–08:00`; `07:49–09:00`) |
| **M6** | `for f in …; do awk '/^## /{if(h!=""){printf "%4d  %s\n", NR-s, h} h=$0; s=NR} END{if(h!="")printf "%4d  %s\n", NR-s+1, h}' "$f"; done` | section line mass across 954 lines: **Predictions 480 (50.3%)**, Trades 130 (13.6%), Session Summary 92 (9.6%), Measured Facts 33 (3.5%), Lessons 8 (0.8%), Local events 26, review blocks 49, live-read 8. A script can emit **≈24%** verbatim today (trades + summary + the 2 typed header nets); the other half is the human pre-trade write |
| **M7** | `for f in testing_trading-11_2*/*.md; do echo "== $f"; grep -n '^## ' "$f"; done` (the dispatch's fingerprint command) | H2 counts 4/7/4/5/4 for the 5 reports; the template declares **4 documents per session** (`## 1`–`## 4`) and the "follow the 11_24 structure" line at `template_11_25_session.md:1`. Confirms the split habit is a template instruction, not an author choice |

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative and why |
|---|---|---|---|
| **E1** | What the ONE report file is | **The instrument-day file**; blocks are fragments that render *into* it. 5 → 2 files | **One file per block + a generated day index** — it re-creates the multiplication the split habit already produced, and the index is precisely the file nobody opens (the corpus proves it: the only day total that exists lives in a *footer*, not an index) |
| **E2** | Where the live write goes | **Append-only block fragments** (`journal/<date>/<block_id>.md`), rendered into the day file at block close; the renderer is one-way and idempotent | **Editing the day file live** — two writers (renderer + human) on one mutable document during an open position; a 15:00 render would overwrite a 09:05 annotation. Also breaks `render_hash` |
| **E3** | What happens to a fact whose source cannot be reproduced | **`fact_status='unverified'`, rendered with a flag, never usable as a premise ref** | (a) *Backfill a source after the fact* — invents a query the author never ran, i.e. hindsight in a provenance field; (b) *delete the row* — loses the evidence that the trader traded off an unreproducible number, which is itself a finding (3/15 rows today) |
| **E4** | The dedup rule | **Write once, cite by id.** Doctrines/standing rules → `reference/` (once). Anything day-scoped (day net, day headline, carried lesson set) → the day file (once). Anything block-scoped (facts, predictions, trades, review, signs) → the block (once). No text is written in two places; a cross-reference is a field, not a copy | **Keep copies + add a checksum per copy** — 47 texts / 187 redundant lines is not a checksum problem; a checksum would have to fail on 4 of 5 files every session to be honest |
| **E5** | Section order | **Loss-first** (§1.3), derived from the 30-second question | **Chronological (prototype order)** — it is the author's working order, and M6 shows it puts 50% of the file (predictions) *before* the money the reader came for |

---

## 8. Risks

**Load-bearing — the day file turns a write-once artefact into a shared mutable document.** If the renderer is allowed to rewrite the day file while a block is live, then the one section that must be written *during* a position (predictions, §2.4) is the section most exposed to being overwritten, and the loss is silent: the file still looks complete. Mitigation is architectural, not procedural: block files are append-only and never edited; the day file is generated; every human cell is an `annotation` row with `created_utc` + `render_hash`, so a render that would drop an annotation fails instead of succeeding. **If this mitigation is not built, E1 must be abandoned and the block file stays the report** — the day layer becomes a derived view with no file of its own. That is the fallback and it is acceptable; the reverse (day file, live-edited) is not.

**Second-order (a) — a day-level Lessons section will be written as a synthesis and will be generic.** The corpus's lessons are block-scoped and specific (6 lessons at `11-25_EU:152-159`, all about the 07:35 flip). Forcing one day-level lesson invites "I must be more patient". Mitigation: the day's Lessons section is a **selection** (`day.lesson_ref = which block's lesson survives`), never a synthesis; the day headline is the only place a cross-block sentence is allowed, capped at 12 words.

**Second-order (b) — provenance gates will be satisfied by typing plausible numbers.** `n=17` is easy to type. Mitigation: `source_ref` must be a query id that the gate can re-run, and `fact_status` is set by the gate, never by the author. If the gate cannot run the query, the fact is `unverified` by default — the same anti-self-attestation rule tinsel applies to `as_of_utc`, applied to the sample instead of the clock.

**Second-order (c) — a day file is 570 lines (the 11-25 corpus), which is past the point where a 30-second read works.** Mitigation: the reading surface is the first 30 lines (header + block-net table + headline); everything below is drill-down. This is a renderer requirement, not a hope: the header block must be complete before the first trade row and must not exceed ~25 lines.

---

## 9. What this version does differently

Every item below is new to the record. The ban item it is **not** is named after each — **7 items, 0 overlap**.

1. **The container: day file, block sections, 5 files → 2.** *Not* ban A.1 (which grounds the 8 sections per file — I keep all 8 names and contents untouched) and *not* ban B.8 (which fixes the 0-trade file at 5 sections — a within-file question; mine is a between-file question). Neither prior plan says how many report files exist.
2. **A day grain that is not `session_ledger`.** `day_rollup` is one row per day and is the only writable day total. *Not* tinsel's `session_ledger` (adopted as **block** grain, untouched) and *not* raccoon's header fields (`prior_block_net`/`day_to_date_net` are typed decimals; mine has no writer, only a renderer). This is the answer to H's "where do the day's totals live".
3. **Two-author report: `annotation` + `report_file` + `render_hash`.** *Not* raccoon §5 (a field dictionary — it never says who writes a field) and *not* tinsel's `recorded_at`/`resolved_at` (prediction timestamps only, and about ordering, which she owns). This is the answer to M, and it is what makes E2 safe.
4. **The measured-fact provenance triple (`n_num`/`n_den`, `sample_start`/`sample_end`, `source_ref`) + `fact_status`.** *Not* ban A.1 (raccoon lists the section) and *not* `as_of_utc` (tinsel's field says *when* it was read — a clock; mine says *over what population* and *from what artifact* — a sample). The measured gap: **0/15 facts carry either**, and one table mixes n=17/15/5.
5. **The handoff gate: a predecessor must resolve to a stored block.** *Not* tinsel's `prior_block_ref` (her field is derived and she measures that it exists in 2 of 3 files; the *verification* — 2 of 4 claims point at a window no file declares — is not in either proposal) and *not* raccoon's `day_to_date_net` (a number, not a reference).
6. **A quantified dedup rule over the whole duplicated set, not just the doctrine table.** **47 texts / 234 lines / 187 redundant copies.** *Not* raccoon §3a (kills the 7-row doctrine master table) and *not* tinsel §3a (kills the hand-maintained template fence) — those are two instances; mine is the census plus the write-once/cite-by-id rule, which also covers schema labels (`---|---`×5, the scenario header ×5).
7. **The reading task and the order it implies.** *Not* raccoon §1 (contents, not sequence) and *not* ban B.8 (file composition) — all three drafts inherit the prototype's chronological order, and none states who opens the file or what it must answer. The order is now derived from a stated 30-second question, and the first section to drop is named (Signs Missed).

**Explicitly not touched** (re-proposal would be failure): `capture_ratio`/D3 · D1's 13:87 · `trade_group`/`coexit_group`/`qty`/`flip_ref`/`stop_kind` · the premise triple · `as_of_utc` · the 83 refs / 3 namespaces / `R-ENTRY-01/02` · `session_ledger` · `block_id` + the EU alias map · the ≤10-word cap and its `call_*` replacement · the two-axis prediction state · `scored`/`4/13` · `written_at`/`recorded_at` · the 0-trade 5-section shape · the CSV reality (9 files/115 rows, parenthesised negatives, `Profit + Commission`) · M4's 1/13 stop/target and D6 · D2/D4/D5 · R1–R4 · the read-less protocol · the 3 trade schemas / en-dash / `Stop1 (dragged)` / `Entry`-as-exit.

---

REVIEW

DONE: Designed the S2 report at the **day** grain: one instrument-day file (5 prototypes → 2 files), block as a fragment-rendered section, an 8-section grain map, a `day_rollup` above tinsel's `session_ledger`, a spine/annotation split (who can render vs who must type), and a measured-fact provenance triple with an `unverified` verdict. 7 non-overlapping items in §9; 6 of 6 open questions H–M answered with a command each.

DEFERRED: (1) Whether the day-file renderer can be built without a dedicated tool — no generator exists in the repo and I was scoped to plans only; (2) MAE/MFE coverage and report-row↔grid-row mapping (outside the 7-file budget, already deferred by tinsel, and not decision-changing for the container); (3) the `#NNN` ref namespace resolution — untouched by design (tinsel owns it).

FILES: `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S2/seaglass-alpha/S2_REPORT_v2.md`

VERIFIED: M1 `awk` over trade rows → 87 rows, block nets 5513.40/−563.20/2432.92/1231.96/1671.00, day sums 4950.20 and 5335.88 · M2 `grep 'on the day|day total|Day so far|Prior block'` → 2.19× phrase collision, 1 of 2 days declares a day total · M3 `awk` dedup census → 47 texts / 234 lines / 187 redundant copies of 719 non-blank · M4 `sed`+`grep -c` over both facts tables → 15 rows, 12 with a denominator, 0 with a date range, 0 with a source, populations {17,15,5} in one table · M5 `sed -n '1,8p'` + PF recompute → 4/5 headers claim a predecessor, 2 verify exactly (PF 1.3578→1.36), 2 cite a non-existent window · M6 `awk '/^## /'` spans → Predictions 480/954 lines (50.3%), Trades 130 (13.6%), Summary 92 (9.6%), Facts 33 (3.5%) · M7 fingerprint `grep -n '^## '` → H2 4/7/4/5/4 and the template's 4-doc declaration.

UNCERTAIN: (a) That a 570-line day file stays readable — mitigated by a ≤25-line header requirement, not proven; (b) `day_headline` may be written by nobody on a bad day, leaving the field empty exactly when it matters most (the corpus's only headline is in a footer written after a strong day); (c) whether the "rank the block nets in the header" table is worth the lines it costs — it is 3 rows today and could be 6 on a busier day.

NEXT: Take E1/E2 and gate 6 (spine|annotation|reference classification) to the S1 migration owner — the classification is the one step that must precede template generation, and it is the cheapest gate to prototype on the 11-25 corpus (3 blocks, 222+182+167 lines).
