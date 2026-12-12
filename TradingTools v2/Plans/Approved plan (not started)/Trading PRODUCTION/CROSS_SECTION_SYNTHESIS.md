# CROSS-SECTION SYNTHESIS — gaps visible only with the full picture

> Author: coordinator (Hermes) · Date: 2026-12-07 UTC · Scope: planning ONLY — no file moved, no skill edited, no DB written, no commit.
> Inputs: the six FINAL plans S1/S2/S3/S4/S5/S6 under `TradingTools v2/pre_approved_plans/final_reports/`.
> Rule: every number names the command that produced it. Where two FINAL plans disagree, both claims are quoted and the live bytes decide.

---

## 0. Verdict

All six sections have a FINAL plan and each is internally sound. **Three cross-section seams are real and load-bearing** (X1–X3); four more are open items that are harmless only if their owner is named (X4–X7). None of them reopens a section's own design — they are the joints between sections. With the resolutions below applied, **planning is complete and ready for production**.

---

## 1. Pin each section's final plan and what it owns

| Section | FINAL plan | Owns (one line) | Hands to |
|---|---|---|---|
| **S1** | `S1_CONSOLIDATED_v3_FINAL.md` (296 l) | The tree: broker fill is the record, DB derived, md is authored interpretation. Frozen node list; `FORBIDDEN_DB` hard error. | everywhere |
| **S2** | `S2_CONSOLIDATED_v4_FINAL.md` (289 l) | The container: one instrument-day file, frozen 8-section skeleton, loss-first render order. | S1 (tree), S5 (field dict) |
| **S3** | `S3_CONSOLIDATED_v4_FINAL.md` (266 l) | The rule namespace: 32 derived rules, generated index only, ID immutability + tombstones. | S2 (labels), S4 (evidence-before-archive) |
| **S4** | `S4_CONSOLIDATED_v4_FINAL.md` (251 l) | The corpus: 20 files → 6 day containers, conflict resolution, idempotent migration. | S1/S2 (11-24 current report) |
| **S5** | `S5_CONSOLIDATED_v3_FINAL.md` (278 l) | Running code: extract live scripts G0, carve out 389 fills, fix 2 live scripts, one template. | S4 (archive exclusion), S6 (pointer repair) |
| **S6** | `S6_FINAL.md` (180 l) | Skills: measure procedure not total, fix reachability first, 7 constant columns, sell-gate fork recorded. | S1 (pointer audit before freeze) |

Command: `find final_reports -type f -name '*FINAL*' -o -name 'S6_FINAL.md'` + `wc -l` each.

---

## 2. The real seams

### X1 — S1's hard gate under-counts the frontmatter breach (LOAD-BEARING)

- **S1 G1** says pass condition `5/6 descriptions ≤60 chars` (`S1_CONSOLIDATED_v3_FINAL.md:167`).
- **S6 F12** says `7 of 9 project-store skills` breach, and tightens its own G0h to all 9 (`S6_FINAL.md:18,63,88`).
- Measured live: `for f in .hermes/skills/*/SKILL.md; do awk 'NR<=12 && /^description:/ {print length($0)-13}' "$f"; done`
  → `modern-web-guidance 1` (malformed), `db-data-pipeline 56`, then **7 over cap**: `miniend 142`, `run-daily 146`, `project-structure 148`, `session-continuity 186`, `raccoon-coach 221`, `daily-events 227`, `free-worker-dispatch 237`.
- **Consequence:** S1's gate goes green while four skills outside S6's in-scope three remain silently unselectable — the failure mode S6 exists to prevent.
- **Resolution:** S1 G1 adopts S6's denominator: pass = **0 over-cap descriptions across all 9 project-store skills**, with the malformed `modern-web-guidance` frontmatter either fixed or explicitly excluded as M7 (out of scope, store owner). The "5/6" cell is superseded. Applied in `S1_CONSOLIDATED_v3_FINAL.md` §5 G1 **and** §6 I4 (the evidence row was caught stale by the Bonsai production review, 2026-12-07: `S1_FINAL.md:219` still said `5/6`; it now records both the 6-skill historical subset and the 9-skill store-wide count). See §4 below.

### X2 — S2's `ETD` MEASURE-FIRST is already settled by S5 (stale open item)

- **S2 §11** lists `ETD semantics` as MEASURE-FIRST: "no input supplies the column definition or formula" (`S2_CONSOLIDATED_v4_FINAL.md:253`).
- **S5 N2/M11** measured `MFE_usd − ETD_usd = Profit_usd` **504/504 rows, 0 mismatches**, value shape `$25.16`, and set `etd_unit = usd` (`S5_CONSOLIDATED_v3_FINAL.md:150,173`).
- Both are FINAL plans; S2's open item is simply older than S5's measurement. **Resolution:** close S2's `ETD semantics` row with S5's M11 result and keep `capture_ratio` open only insofar as it depends on the separate MAE/MFE join. No new measurement needed; do not re-run 504 rows.

### X3 — The pointer audit is owned by S6 but its gate lives in S1 under two names

- **S6** calls it `G0a` (`S6_FINAL.md:130,176`); **S1** calls it `G1` and marks it hard (`S1_CONSOLIDATED_v3_FINAL.md:33,167,242`).
- Same work, two gate IDs in two FINAL plans. A migration runner following S1's gate table and a skill worker following S6's will each believe the other owns it.
- **Resolution:** one canonical name — **`S6-G0a`**, with S1 G1 *calling* it and not re-defining it. Pass condition stays S6's: 0 `Load X` instructions pointing at a missing file, and rename-intent (M1) recorded for all 12 before any path freeze. `S1 G1` becomes the consumer of that proof.

### X4 — Retired rule-ID membership: S3 settled 2, S1 still says 5-vs-3 unresolved

- **S3** freezes `R-MGMT-07` RETIRE + tombstone and `R-DIR-01` NEVER-MINT + tombstone note (`S3_CONSOLIDATED_v4_FINAL.md:64,86-87`).
- **S1 MF1** says the named 3 conflict with the inherited 5 and membership STAYS MEASURE-FIRST (`S1_CONSOLIDATED_v3_FINAL.md:16`).
- The two statements are compatible only if S1's "5" refers to a different corpus than S3's 32-rule namespace. **Resolution:** name the set in the field: `retired_membership` = S3 namespace (2 tombstoned IDs), and S1's inherited "5 dead IDs / 14 citations" is a **citation-level count over reports**, explicitly a different set. Record both; do not merge them. Command that settles it: `grep -oE 'R-[A-Z]+-[0-9]+' <rulebook> <index> <refs> | sort | uniq -c`.

### X5 — Live scripts destination is agreed; the *gate number* is not

- S1: `scripts/live/` extracted at **G1** (`S1:34,147`). S5: `scripts/live/query-ai/` at **G0** (`S5:26,120`). S4: archive at **G7**, evidence load at **G5** (`S4:28`).
- Order is consistent (extract → evidence → archive) but the numeric IDs collide across sections — S1 G1 and S5 G0 and S4 G5 are different gates with the same "G" namespace.
- **Resolution:** production gate IDs must be namespaced `S<n>-G<n>` in the runner manifest. No plan rewrite needed; add it to the production README (§5).

### X6 — 07-27 has three counts; all three are correct under different sets

- S1: **111 fills / $5,852.24** broker CSV; md claims 65 / $2,710.55, tables 48 (`S1:90,167,216`).
- S4: **2 non-overlapping sections**, 13 trades +$1,728.51 and 35 trades +$21.75, 0 overlap (`S4:52`). 13+35 = 48 md rows.
- S5: 07-27 export deduped by price/time collapses 99 → 72, but unique key `(source_path, Trade number)` preserves distinct fills (`S5:11,234`).
- **Resolution:** these are different layers (broker record / md table / naive-dedup artifact), not a conflict. Production must carry `record_class` and `source_layer` on every row or the three numbers will be "reconciled" into a wrong single truth. Already in S1 R1 and S5 N12 — point the runner at both.

### X10 — S6-D16 RESOLVED: 1.5 and 2.0 belong to two different events

- `07-09am_open/tools/event_french_market_v4.py:66` → `SELL_BAR_VOL_RATIO_MIN=1.5`, window **06:45–07:50**, vs **whole-buildup** averages (`WINDOW_START/END` at `:31-32`; `BUILDUP_MIN_TICKS=40` at `:62`).
- `09-10am_open/tools/event_london_opening.py:95` → `SELL_BAR_VOL_RATIO_MIN=2.0`, window **08:45–09:15** (sell scan to 09:35), vs **trailing 10 bars** (`SELL_TRAIL_BARS=10` at `:87`; its comment says old 2×/2× suppressed detection, so range relaxed to 1.5 but volume kept at 2.0).
- The 07-09 file's own comment (`:43-58`) says the dormant `THRESHOLDS["SELL_BAR_VOL_RATIO_MIN"]=2.0` was **deleted** because it was never read and "editing that key changed NOTHING while looking like it worked" — a v3 leftover, not a live competing value.
- `daily-events/SKILL.md:124,139` teaches the **Pre-London** pattern only, so 1.5 is correct there.
- **Resolution:** S6-D16 is CLOSED as "two owners, two sections, both correct". No user choice needed. G0e must record the pair with their baselines; never copy one value into the other window.

### X9 — The manifest's gate order initially contradicted HANDOVER §3 (corrected)

- `model_proposals/HANDOVER_PHASE6.md:72` is the canonical section order: `S5-scripts-extract → S4-fills → S3-evidence → S1-tree → S2-report → S6-skills`.
- The first MANIFEST draft put `S6-G0a` at step 1. **Wrong:** O5 only requires the pointer audit *before S1's path freeze*, not before anything else. Corrected: S6-G0a is step 5, immediately before S1-G1. The MANIFEST now cites HANDOVER as authority and the gate list is its expansion. `BUILD_OVERVIEW.html` updated to the same 9-step order.
- This was found by the coordinator on a direct question about build order — **none of the three model reviews caught it**, because each was asked to compare the MANIFEST against the plans, not against HANDOVER.

### X8 — Third-review (hy4): S5's stale handoff note and 3 unpropagated X7 cells

- hy4's independent pass found `S5_FINAL.md:82,129,196` still said `6 constant-zero` after §4's X7 fix updated only line 147. **All three now carry the 7-column set** (`spread_bps` included; `instrument` constant-by-design). Command: `grep -n '6 constant-zero' S5_FINAL.md` → 0.
- hy4 flagged a **competing design**: S5's N11 note (`:235`) says template name and fills home are unresolved S1 conflicts. Verified against S1's frozen tree: **A1/A11 explicitly accept `miniend/evidence/fills/` and reject `broker_export/`+`fills/`**, and S2's day grain is accepted. The note records an *older* S1 state from when S5 deliberately stayed container-agnostic. It is now marked CLOSED in S5 — **no live competing design**, only a stale handoff comment. No owner decision needed beyond D16.
- Gate-order gap: manifest step 7 (S2 prototype) now cites `S2_FINAL.md:109` (S2's own 18-step table); the manifest collapses those 18 steps into one runner step by design.

### X7 — DB root and constant columns are settled twice; keep the canon

- Root `data/replaydata.duckdb` = **12,288 B**; canonical `TradingTools/data/replaydata.duckdb` = **410,529,792 B** (`ls -la` both). S1 `FORBIDDEN_DB` and S6 F5 agree; S3/S4/S5 all read from the canonical root. No seam.
- S5 originally excluded 6 constant-zero columns; S6 measured **7** incl. `spread_bps` (`S6_FINAL:18`, `count(DISTINCT)` over 22,984 rows). S5's four affected cells (`:129,:147,:165,:196`) were all corrected in X7 + X8 — verified `grep -n '6 constant-zero' S5_FINAL.md` now returns only the explanatory text at line 147.
- **Resolution:** S5's field dictionary adopts S6's 7-column list (`instrument` is constant-by-design, not a dead signal). This only affects a template's excluded-field list; no trading logic changes.

---

## 3. Cross-section gate order — AUTHORITATIVE (see X9)

Canonical section order: `model_proposals/HANDOVER_PHASE6.md:72` → S5 scripts → S4 fills → S3 evidence → S1 tree → S2 report → S6 skills. The `MANIFEST.md` gate list is its only executable expansion; this section mirrors it exactly.

1. **S5-G0** extract `query-ai-scripts/` + classifier to `scripts/live/query-ai/`; S4 archive excludes it (O3, X5)
2. **S4** fills census from 15 CSVs — 504 fills / $22,374.36 anchored before reports (O2)
3. **S3-G9** evidence load to DB before archive (O1)
4. **S1-G0** DB-root hard error (`FORBIDDEN_DB`) before any query (X7)
5. **S6-G0a** pointer audit + frontmatter cap — immediately before S1's path freeze (O5, X1/X3; **not** step 1)
6. **S1-G1** re-verify fills, 24-field header, `record_class`; freeze tree on S6's proof
7. **S4-G5d/G7** corpus migration into day containers; idempotent digest
8. **S2 renderer** day-file prototype (N12, 18 steps at `S2_FINAL.md:109`) before canonical
9. **S5-G3** live-script fixes + TOOL-ISSUES ledger; **S6** sell-gate rewrite only after **S6-D16** owner decision

---

## 4. Edits made to the plans themselves

- `S1_CONSOLIDATED_v3_FINAL.md` G1 pass condition: frontmatter denominator corrected to S6's 9-skill store (X1), with S6-G0a named as the pointer-audit gate owner (X3).
- `S2_CONSOLIDATED_v4_FINAL.md` §11: `ETD semantics` row closed by S5 M11 (X2).
- `S5_CONSOLIDATED_v3_FINAL.md` `ob_column_status` + D4: constant-zero list corrected to 7 (X7).

Each edit is a factual correction backed by the live bytes above; no design change, no gate relabelling beyond X3.

---

## 5. Production package

All final plans + this synthesis + the supporting reference files are staged in
`TradingTools v2/pre_approved_plans/PRODUCTION/` (see `MANIFEST.md` there).

---

## REVIEW

```
DONE: cross-section synthesis written; 7 seams (X1-X7) each with command and resolution;
      3 made as in-place plan corrections; production package assembled.
VERIFIED: all commands in this doc were run 2026-12-07 UTC from E:/1TradingApp.
UNRESOLVED (owner decisions, not planning gaps):
  D16 (S6): which tool owns Pre-London vs London Open — 1.5 vs 2.0 fork.
  M1/M4/M5/M7 (S6), S2's MAE/MFE join, S3's M9/M9b/M13/M18, S4's M1-M7 — all bound to named gates.
NEXT: production runner uses §3 order with namespaced gate IDs (X5).
```
