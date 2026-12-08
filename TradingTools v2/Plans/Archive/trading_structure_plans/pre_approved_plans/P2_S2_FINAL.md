# P2-S2 — NEW REPORT (stable first iteration, XHIGH, improved)

## 1. The 8 sections (name, what goes in, what stays OUT) — aligned to S1 tree + S3 rule IDs
R-IDs cite S3 locked ranges: R-LIQ-01..07, R-ENTRY-01..10, R-MGMT-01..09, R-MISTAKE-01..04, R-SESSION-01..03.
1. **Header** — market, mode, prior block, isolation note. OUT: local events, doctrines, sentiment. → session/
2. **Active Lessons** — prior lessons by L-ID, one line each. OUT: full text, rule text, standing rules. → session/
3. **Measured Facts** — statistical-edge table (p-value, volume gate, shapes, peaks) + one-line read. OUT: cross-session aggregates, H2/spike. → session/ (data/)
4. **Predictions** — per trade: status, prediction ≤10 words, rationale, key levels (DB), A/B/C, risk plan, rules checked (R-IDs), outcome. OUT: re-printed trade rows, placeholders. → session/ (data/)
5. **Trades** — #, Dir, Entry→Exit, Time, exit reason, P&L, net row. OUT: session-summary metrics, outcome re-printing. → session/
6. **Trade Review** — entry quality, alignment, MAE/MFE, exit-quality score, violations by R-ID; cluster: net, damage, common factor. OUT: narrative, rule text. → session/ (rules/)
7. **Signs Missed** — Time, Close, Vol, OBV, MFI, Read; only bars not acted on. OUT: acted-on bars, every-bar dump. → session/ (data/)
8. **Lessons** — clusters, failure + root cause, tagged interpretations, corrected rules (L-ID), rules to drill next. OUT: pattern library, coaching tone. → session/ (rules/)
All 8 sections = one document in session/ (template: session/template/session_template.md; naming per S1 §2).

## 2. What the prototypes add/change vs the proposal (from the medium run — keep, don't redo)
- **S3 grounded:** 11_25 has real measured-facts tables (p=0.049, volume gate, shapes, peaks); 11_24's H2 + spike alignment subsume.
- **S4 matches:** prediction blocks (≤10 words, A/B/C, DB levels, risk plan).
- **Prediction outcomes + session summaries duplicate the trades table** — net row is the single source.
- **Trade table columns inconsistent:** "P&L" vs EU's "Ticks + Net" — standardize.
- **EU file (full-day) has NO measured facts** — S3 only fits defined open blocks.
- **11_24 prep file** is a pre-session plan, not a session report.
- **11_25 template says "follow 11_24 structure"** — 4-doc split obsolete; **pattern log** is cross-session reference (NO-FIT → reference doc).
- **S6/S8 fields are NEW:** MAE/MFE, exit-quality score, violations by ID, L-IDs, interpretation tags — none in any prototype.

## 3. What dies and why
- **4-doc-per-session split** — one file, one session, one read.
- **Inherited doctrines / standing rules** — copies of reference doc; cite by ID.
- **Pattern library in trade-analysis.md** — one day's patterns; survivors already in rule book.
- **Raccoon coaching table** — coaching tone, not data report.
- **Pre-trade checklist + exit decision matrix** — in-trade tools, not after-the-fact report.
- **"What the data doesn't capture"** — data-systems note, not session report.
- **Prediction outcome re-printing trade rows; session summary metrics** — duplicate the trades table.
- **Mid-session session summary** — superseded copy.
- **Placeholder "rules checked"** — must be filled at entry.
- **Pattern log as session report** — cross-session reference (reference/pattern-log.md).
- **Scanner bug docs / multi-wave decline fix** — project/tooling docs, out of scope.
- **Blank "key levels" blocks + "pause playback" footers (11-24 EU)** — empty scaffold / PROCESS.TODO-MARKER (S1 §3).

## 4. Open decisions + my recommendation
- **Prediction outcome:** fold into trades table or keep as short comparison? **Keep as short comparison** — the gap IS the protocol.
- **S3 for full-day sessions:** **Allow partial S3** — measure only blocks with a defined statistical edge.
- **Trades table columns:** **Standardize** (#, Dir, Entry→Exit, Time, exit reason, P&L ticks + $, net row).
- **Pre-session plan (11_24 prep file):** **Separate document type** — session/template/pre_session_prep.md.
- **Trade review depth:** **Table for all trades + short paragraph for the most instructive 1-2.**

## 5. What must be MEASURED before building
- **MAE/MFE in bars_1min** for all prototype trades? If not, S6 cannot be filled.
- **OBV/MFI per bar** in DB for signs-missed? If not, S7 cannot be produced.
- **Trade count distribution** (3/13/19/25) — calibrate review depth to median session size.
- **Rule ID coverage:** do all cited violations exist? (Medium run cited R-EXIT-01 — no R-EXIT range in S3; exit rules are R-MGMT-01..09. Verify.)
- **S1 "5 current reports"** — reconcile against actual 11_24/11_25 files before migration step 4.
- **R-MGMT-07 (S3 gap)** — locate in source rulebook; report cannot cite an unlabelled ID until S3's label pass completes.

## 6. One risk
The S6/S8 fields are completely new — no prototype ever produced them. If too heavy or unclear, the trader skips them and the report loses its core value: the prediction→outcome gap. The protocol requires the prediction written BEFORE the trade; if the fields are too complex, that pre-trade writing collapses.

## 7. Improvements over the medium run (what you changed and why)
1. **Each section names its S1 destination folder** (session/, data/, rules/) — the medium run listed only contents, so the rebuild was not mechanical.
2. **Rule IDs replaced with S3's locked ranges** in S4/S6 — the medium run wrote "rules" with no IDs, breaking the "label is destination" invariant.
3. **Fixed the phantom R-EXIT-01** — no R-EXIT range in S3; exit rules are R-MGMT-01..09. Flagged for verification, not carried forward.
4. **Applied S1 §2 naming to the actual reports** (2026-11-24_NQ_EU.md, 2026-11-25_NQ_0800-0900.md, 2026-11-25_NQ_0900-1000.md) — the medium run never named the output files.
5. **Pattern log → reference/pattern-log.md** — the medium run said "reference doc" without naming the folder.
6. **Pre-session prep → session/template/pre_session_prep.md** — the medium run called it a separate type but never placed it.
7. **Added S1 §3 report-specific deaths** (blank key-levels blocks, pause-playback footers) and the "5 current reports" reconciliation as measurement items.
8. **Added the S3→S2 dependency**: the report's rules-checked/violations fields depend on S3's label pass finishing (R-MGMT-07 gap), so build order is S3 labels before S2 template build.

## 8. Second-order effects the medium run would miss
If S2 cites rule IDs that S3 has not yet labelled (R-MGMT-07 is the known gap), the rebuild produces reports referencing IDs the consolidated rulebook does not contain — a silent broken cross-reference across the whole tree, only caught when a trader can't resolve the ID. Mitigation: pin the locked label vocabulary (S3 §3) as the ONLY ID source for S2 fields, and finish S3's label pass before building the template.
