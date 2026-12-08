## 0. What changed vs v1, in one block
- **Improved — F6/F6b:** verified `bars_1min` has 7 total constant columns; `instrument` is constant `NQ`; six constant-zero numeric columns are `spread`, `spread_bps`, `bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`, `liquidity_score_0_10`; inherited six/fewer lists and `book_imbalance` shorthand are corrected. Source: prescribed read-only DuckDB run; hy4 v3 C1/W5/W6 attribution.
- **Improved — F12:** 3/3 in-scope descriptions exceed 60 chars; measured 219 / 140 / 225 (raccoon-coach / miniend / daily-events); 0 provenance fields; require trim + `owner`, `last_verified`, `verify_command`. hy4 v3 separate extraction reports 221 / 142 / 227 but agrees on 3/3 breach.
- **Unchanged / unresolved:** v2 settled dir=475, procedure=271/162/136, M6 closed; F4 real count and G6 owner/acceptance remain unverified; nothing is dropped silently.

## 1. Build order this section sits in (HANDOVER §3) — UNCHANGED from v1
v2 order retained: S1 tree after S6-G0a pointer audit; O5 blocks S1 path freeze; G0 before trim; G0a before G2; G0e before `daily-events` rewrite; G6 before scope lists; no moves.

## 2. The census — measured 2026-12-07 (all 3 in scope) — **RE-MEASURED**
v2 settled census retained: `daily-events` directory=475; procedure `raccoon-coach` / `miniend` / `daily-events`=271 / 162 / 136; 3 in-scope skills; M6 closed; new verified `bars_1min` measurement is in §3, not a re-measurement of settled v2 census.

## 3. The load-bearing findings (each with its command) — corrected
- **F6/F6b VERIFIED:** read-only per-column `count(DISTINCT)` scan over `DESCRIBE bars_1min` columns on canonical `TradingTools/data/replaydata.duckdb` returns `rows 22984 constant 7`; constant columns: `instrument`, `spread`, `spread_bps`, `bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`, `liquidity_score_0_10`; `instrument=NQ`; six numeric columns are constant zero; separately, hy4 v3 C4 reports 11 named / 15 absent for F6; actual column name is `book_imbalance_0_5`, not `book_imbalance`.
- **F12 VERIFIED:** `raccoon-coach` 219, `miniend` 140, `daily-events` 225 vs 60; 3/3 over cap; no `owner` / `author` / `last_verified` / `verified_at` / `verify_command` / `version`; required provenance = `owner`, `last_verified`, `verify_command`; raw provenance `grep` exit 1.
- **Other findings:** F4 accurate recount not verified in v3-SEAGLASS; G6 owner/acceptance not verified; v2 F1-F14 otherwise retained.

## 4. Dispositions (17) — unchanged from v1 except where noted
Keep all 17 v2 dispositions; sharpen disposition 7 to list 7 total constant columns, six constant-zero numeric columns, `instrument`, and `spread` named-but-dead; disposition 13 uses `owner` / `last_verified` / `verify_command`; disposition 12 F4 remains conditional on accurate recount; no disposition dropped. hy4-only extras not merged because not re-measured here.

## 5. Migration order with gates — **TIGHTENED** (3 gates changed from v1)
Keep v2 15 gates; tighten S6-G0d constant list; S6-G0h F12; S6-G0a F4 only when accurate 12-list `test -e` results exist; S6-G6 store tags retained but owner + acceptance command verification remains separate; no gate removed.

## 6. Field dictionary — deltas only (unchanged from v1 + one addition)
Retain v2 fields; make `signal_columns[]` exclude `instrument` + six constant-zero numeric columns; `frontmatter.description_chars`, `provenance_present`, `skill_store` reflect verified F12; add `constant_columns[]` only as hy4-attributed sharpening; no renames.

## 7. Decisions (15 — D14 replaced)
Retain D1-D13 + D14' + D15; D7 schema uses measured constant list; D11 frontmatter trim + provenance; D14' store tags; no decision removed; hy4 v3-only D16/D17 not imported because not re-measured in this retry.

## 8. Rejected because (explicit) — v1's list with one entry REMOVED
Keep v2 rejected list; correct "documenting all 26 columns without a zero-signal note" to require the 7-constant / six constant-zero + `instrument` note; reject `book_imbalance` shorthand when actual column is `book_imbalance_0_5`; reject treating `spread`, `spread_bps`, `bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`, `liquidity_score_0_10` as usable signals; nothing removed without reason.

## 9. Open / MEASURE-FIRST — M6 now CLOSED, others carried
Carry M1 F4 rename-intent, M4, M5; F6/F6b closed by current measurement; M6 closed; F4 accurate recount + G6 owner/acceptance verification + F12 rollout remain next; hy4 v3 reports M2/M3 status but this retry did not re-measure them.

## VERIFICATION — every command run in producing v2, and its result
All checks read-only; working dir `E:/1TradingApp`; UTC literal. Heading text preserved from v2; this section records v3-SEAGLASS runs.

**Prescribed measurement (exactly one DB measurement in v3-SEAGLASS):**

```bash
E:/1TradingApp/.venv/Scripts/python.exe -c "
import duckdb
c=duckdb.connect(r'E:/1TradingApp/TradingTools/data/replaydata.duckdb',read_only=True)
cols=[r[0] for r in c.execute('DESCRIBE bars_1min').fetchall()]
out=[col for col in cols if c.execute(f'SELECT count(DISTINCT \"{col}\") FROM bars_1min').fetchone()[0]<=1]
print('rows',c.execute('SELECT count(*) FROM bars_1min').fetchone()[0],'constant',len(out),out)
"
```

**Exact result:** `rows 22984 constant 7 ['instrument', 'spread', 'spread_bps', 'bid_depth_0_5', 'ask_depth_0_5', 'book_imbalance_0_5', 'liquidity_score_0_10']`. `instrument` = constant `NQ`; remaining six are constant-zero per hy4 v3 W6 attribution; `spread` was named but dead. hy4 v3 C1/W5/W6 + C4 attribution cross-checked; not re-measured beyond prescribed command.

**F12 verification (measured on actual frontmatter, 3 in-scope skills):** `raccoon-coach` description_chars=219; `miniend`=140; `daily-events`=225; cap=60; 3/3 over; provenance found=none; checked `owner`, `author`, `last_verified`, `verified_at`, `verify_command`, `version`; required `owner`, `last_verified`, `verify_command`. Raw provenance `grep -niE '^(owner|author|last_verified|verified_at|verify_command|version)[[:space:]]*:'` over 3 `SKILL.md` → no output, exit 1. Numbers name the Python `len()` + frontmatter extraction check + raw `grep`, not estimates.

**Source reads:** targeted `grep`/`sed` on `S6_CONSOLIDATED_v1.md`, `S6_CONSOLIDATED_v2.md`, `P2_S6_FINAL.md`, `P3_S6_DATA.md`, hy4 / raccoon / seaglass-alpha / tinsel-alpha `S6_SKILLS_v2.md`, `HANDOVER_PHASE6.md`, `PROPOSAL_FORMAT.md`; hy4 `S6_CONSOLIDATED_v3.md` read targeted, facts marked hy4 attribution; no whole-file dumps. hy4 not copied for F4/F12 where own measurement exists. F4 preliminary `test -e` candidate list from earlier run is not a verified final count; F4 remains explicitly unverified. G6 presence in v2 read, but owner/acceptance verification not run.

**Recovery / scope checks:** output existed; current file had 12 section headings + placeholder lines; v2 exact `## ` headings restored; no new repo files; no skill edits; no file moves; no DB writes (`read_only=True`); no commits. Final no-placeholder scan + heading diff run after writing.

## REVIEW
```text
DONE: v3-SEAGLASS skeleton finished in place; all 12 section bodies replaced; verified F12 + F6/F6b additions; F4/G6 limitations recorded; no placeholder lines remain.
IMPROVED: corrected constant-column claim from inherited six to measured seven total (six constant-zero numeric + `instrument`); added `spread_bps`, corrected `book_imbalance_0_5`, flagged `spread` named-but-dead; added F12 measured breach + provenance/trim; sharpened gates/dispositions/fields; preserved v2 settled numbers and rejected alternatives.
UNRESOLVED: F4 real count + list-of-12 `test -e`; G6 owner + acceptance command; M1; M4; M5; F12 actual skill edits (plans only); hy4 v3-only items not re-measured.
UNVERIFIABLE: nothing hidden; F4/G6 not claimed; no source/document mismatch silently patched; no invented commands or numbers.
WORK: Replaced every placeholder line with a short real v3 line; inserted prescribed DB command + exact output; inserted F12 measurement; preserved headings; added verified corrections with hy4 v3 attribution where used.
FILES: E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S6/S6_CONSOLIDATED_v3_SEAGLASS.md
VERIFIED: prescribed DuckDB read-only command -> rows 22984 constant 7 [...]; F12 check -> 219/140/225 + 3/3 + provenance absent; `grep` provenance exit 1; heading diff; no-placeholder scan; file saved.
UNCERTAIN: F4 real count; G6 owner/acceptance; hy4-only facts not re-measured; exact F12 extraction differences between own len() check and hy4 awk check.
NEXT: run accurate F4 `test -e` list-of-12; verify S6-G6 owner + acceptance command; then implement separately (not in this plans-only retry).
FRICTION: recovered pre-existing skeleton; corrected prescribed measurement python path; no repo backup created; original skeleton backed up outside repo.
```
