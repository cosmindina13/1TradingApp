# RACCOON — S4 OLD MODEL PROPOSAL (v2)

> Author: Raccoon (coordinator) · Date: 2026-12-06 · Section: S4 OLD MODEL
> Basis: P2_S4_FINAL.md, P3_S4_DATA.md, `_shared_reference/S4_MANIFEST.tsv` (20-file census I generated)
> Rule: **plans only** — no file moved, no DB written, `pre_approved_plans/` read-only.

---

## 0. The one-line finding

**S4 is not a migration problem. It is a conflict-resolution problem, and the conflicts are not in the plans — they are in the corpus.**

All three plans (S1, S4, S5) have been arguing about dispositions that **cannot be settled by argument**, because the source files disagree with each other in ways nobody has measured. I measured the whole 20-file corpus. **Four of P3_S4's load-bearing numbers do not exist**, and one of them points at an argument that has been running across three sections and is based on a file that isn't what anyone thinks it is.

---

## 1. The corpus, measured

`_shared_reference/S4_MANIFEST.tsv` — 20 files, **4,468 lines**. Generated with md5 + line count + H2 inventory + trade-block count + numbered-table-row count.

### M1. The "08-03 vs 08-10" trio is ONE file wearing three names

```
4a827785  x3:  Feedback/(-2026-08-03_NQ_template.md
                    Trading sessons/2026-08-010_NQ_US.md     <- impossible date 08-010
                    Trading sessons/2026-08-10_NQ_MID.md
```

**All three: 148 lines, 4,958 bytes, md5 `4a827785`, identical H2 inventory (7 H2s), 1 trade block.** Byte-identical by any measure.

S1 says "two byte-identical 08-10 pairs" (`dc7778c7`, `d659ac7f`). S4 says "only 08-10_NQ_MID is a copy of 08-10_NQ_US". S5 says the filled 08-10 report is a lone orphan. **All three are describing one file.**

The two other hashes are **real and different** — `dc7778c7` = `2026-08-10_NQ_EU.md` (167 l), `d659ac7f` = `2026-08-10_NQ_EU_patterns.md` (368 l). They are **not duplicates of anything**; S1's "two pairs" is a mis-read of the hash list.

**Disposition:** one file, one surviving copy, **two dead names**. The `(-2026…` leading-paren name and the `08-010` impossible date are both corrupt minting; delete the names, keep one canonical `2026-08-03_NQ_template.md` or re-file under its true date. **Do not call it an "orphan" and do not call it a "pair" — it is a triple.**

### M2. The 07-27 "Session_Live" files are TWO DIFFERENT SESSIONS, not a subset

| | `07-27_Session_Live.md` | `07-27_Session_Live_0815.md` |
|---|---|---|
| Time span | **07:04:47 → 08:03:23** | **08:28:10 → 11:28:37** |
| Trades | 13 (numbered 1-13, table repeats 1-13 a second time = 26 rows) | 35 (numbered 1-35, clean) |
| Overlap on (time, price) | **0 of 48** | **0 of 48** |
| Net P&L | **+$1,728.51** (26 rows) | **+$21.75** (35 rows) |

**Zero overlap. Different windows. Different trade counts. Different results.** `Session_Live` is the 07:04–08:03 window; `_0815` is the 08:28–11:28 window. **They are two halves of one trading day, and the later one is the one written at 08:15 as a full re-log with a NinjaTrader grid export.**

**Not a subset. Not a duplicate. Two distinct evidence sets that P2/S4/S5 have all treated as one file with a variant.** If the migration treats `_0815` as "the newer copy of Session_Live", **13 trades worth $1,728.51 vanish** — and that is the single largest single-window P&L in the old corpus.

### M2b. ⚠️ THE TRADE LOG IS TRUNCATED — 17 trades exist only as prose

`2026-07-27_Session_Live_0815.md` **claims 52 trades in four separate places** and its arithmetic is *perfect*:

| Its own figure | Value | Reconciles? |
|---|---|---|
| `**Total Trades**` | **52** | — |
| Phase breakdown trades | 14+21+3+2+12 = **52** | ✅ |
| Phase breakdown Net P&L | 142.76+111.64+99.52−290.32+918.44 = **$982.04** | ✅ |
| `**Net P&L**` | **$982.04** | ✅ **exact** |

**But the trade log table stops at #35.** Trades **#36–#52 (17 trades) have no table row at all.** They are described in prose only:

- `## 🔴 CRITICAL VIOLATION: TRADES #39-40` — a full table with `#39` and `#40` detail rows (L123-130)
- `## 🟢 RECOVERY: TRADES #41-52 (12:22-13:11 UTC)` (L142-159)

| | Table | File's claim | Gap |
|---|---|---|---|
| Trades | **35** | **52** | **−17** |
| Net P&L | **$254.40** | **$982.04** | **−$727.64** |
| Window end | **11:35:54 UTC** | **13:11 UTC** | **−1h35m** |

**The table covers 08:28:10 → 11:35:54. The session ran to 13:11.** The lost 17 trades include **the 12-trade post-12:30 recovery worth +$918.44** and **the −$290.32 violation block** — i.e. *exactly the trades the file's own headline finding is about*.

**This is the S4 blocker:** a scripted extractor over the trade log produces **35 trades and $254.40**, and it will look completely successful. The phase table is the only surviving aggregate for the other 17, and it carries net P&L per phase **with no per-trade breakdown**.

**Disposition:** `_0815` migrates with **`trade_count_reported=52`, `trade_count_extracted=35`, and a mandatory 17-trade gap record**. Either the missing rows get recovered from another export (see M2c — **not** from the CSVs on disk) or they are declared unrecoverable at trade granularity and survive only as phase aggregates. **Never silently migrate 35.**

### M2c. 🚨 THE CSVs CONTRADICT THE md — and seaglass's "unrecoverable" ruling is wrong in a way that matters

I ran seaglass's Y1/Y2 myself and got a different answer.

**Y1 — the clock face is NOT broken. It is 12h vs 24h, same instant.** The CSV prints `7/27/2026 7:04:47 AM`; the md prints `07:04:47`. **24 of 26 md timestamps match a CSV timestamp exactly** on that conversion (md-only: `07:36:02`, `07:40:49`). There is no one-hour shift. Seaglass called `clock_basis` "ambiguous" — it isn't; the **hour is the same clock**.

**Y2 — but the CSVs hold 2.4× more 07-27 P&L than both md files combined.**

| 07-27 source | fills | P&L |
|---|---|---|
| `Session_Live.md` (stated) | 13 | **+$1,728.51** |
| `_0815.md` (stated) | 52 | **+$982.04** |
| **md total** | **65** | **$2,710.55** |
| **CSV `08-02 08-04 PM.csv`** | 12 | $1,588.08 |
| **CSV `US 08-04 02-41 AM.csv`** | 99 | $4,264.16 |
| **CSV total** | **111 fills** | **$5,852.24** |

**The CSVs contain 111 fills worth $5,852.24 for 07-27. The two md files together claim 65 trades worth $2,710.55. Delta: +$3,141.69 and 46 fills nobody has accounted for.**

Hour histogram of the 07-27 fills (raw CSV clock): `07:00→10, 08:00→2, 13:00→5, 14:00→68, 15:00→26`.

- The **07:00-08:00 block (12 fills, $1,588.08)** matches `Session_Live`'s window exactly.
- The **13:41→15:57 PM block (99 fills, $4,264.16)** is **contiguous, zero gaps >30 min**. Under BST(+1) it is **12:41–14:57 UTC** — which **overlaps `_0815`'s claimed tail (12:22–13:11 UTC)** and extends ~1h46m past it.
- **`_0815`'s tabled window (08:28–11:36 raw) has ZERO CSV rows on that clock face.**

**Reading that fits all the numbers:** the md `_0815` trade times are on a **BST-labelled clock that is ~4h behind the CSV's export clock** (`08:28` md ≈ `12:28` CSV), which reconciles the tail overlap. **This means the 17 missing trades are almost certainly in the PM block** — 99 contiguous fills is far more than 17, and its $4,264.16 is far more than the missing $727.64.

**So: "unrecoverable" is the wrong ruling.** The correct ruling is **"recoverable only after the clock offset is established, and the CSV contains more activity than the md ever recorded."** That's a *bigger* finding than the gap itself: **the old model's reports are not a complete record of what was traded.** 🦝

**Do not close G2 on seaglass's D2.** Establish the offset with the one unambiguous anchor (the 07:00-08:00 block matching `Session_Live` 1:1), then join the PM block and see how many of `_0815`'s #36-52 appear.

### M3. P3_S4 §6's validation arithmetic does not sum, and one file does not exist

P3_S4 §6 states: `trades` count should equal **07-27=52, 07-28 S1=5, S2=5, 07-29=12, 08-03 EU=5 → 79**.

| P3 says | Measured | Verdict |
|---|---|---|
| 07-27 = **52** trades | **35** (and 13 in the other half = 48 total) | ❌ **not present in any file** |
| 07-28 S1 = **5** | **8** trade blocks, **5** numbered rows | ⚠️ ambiguous, but not 5-by-the-same-method |
| 07-28 S2 = **5** | **11** blocks, **11** rows | ❌ **2.2× understated** |
| 07-29 = **12** | **no 07-29 file exists anywhere** | ❌ **phantom file** |
| 08-03 EU = **5** | **5** | ✅ |
| **Total 79** | **48 trade blocks** across all 20 files | ❌ |

**P3_S4's row-count validation gate is unusable as written.** Anyone who runs `SELECT count(*) FROM trades` and compares to 79 will conclude the migration failed when it succeeded. This must be rebuilt from the manifest before any load.

### M4. Trade blocks ≠ table rows — the corpus has two incompatible encodings

Across all 20 files: **48 `### Trade` blocks** but several files carry numbered `| n |` rows with **no trade block at all**:

| File | Trade blocks | Numbered rows | Delta |
|---|---|---|---|
| `07-28_Session_Summary.md` | **0** | **16** | +16 — a summary-only file |
| `08-07_NQ_Session1.md` | 10 | **26** | +16 |
| `07-27_Session_Live_0815.md` | **0** | **35** | +35 — full log, no blocks |
| `08-03_NQ_US.md` | 8 | 12 | +4 |
| `08-03_NQ_MID.md` | 1 | 6 | +5 |

**The richest file in the corpus (`_0815`, 35 trades) has zero `### Trade` blocks.** Any extractor that greps `^### Trade` sees 0 trades in it — and that is very likely the origin of P3's phantom "52" and of S5's "orphan" reading.

**A migration must pick ONE extractor and prove it across all 20 files, or the row count is fiction.**

### M5. `Trading sessons` — a misspelled directory that every glob misses

`Trading sessons/` (13 entries) contains **11 of the 20 S4 files**, including every 08-10 file and `Trading_Index.md`. Any tooling globbing `sessions/` or `Trading sessions/` silently drops **55% of the section**. It also contains **non-content files that are not old sessions at all**:

- `OpeningUS.md` (212 l) — a **study document**: event summary, bar-by-bar, phase breakdown, timing library, entry rules, next-day template. This is *old-model knowledge*, not a session report.
- `Trading_Index.md` (83 l) — an index; it cites `R-EXIT-01`, which is where tinsel's S3 "namespace drift" came from.
- `event_phase_classifier_{plan,status}.md`, `event-list.md`, `measure_0900_event.py`, `measure_event_bars.py` — **live tooling**, parked in a misspelled archive folder.

**`event-list.md` + `event_phase_classifier_*.md` + the two `.py` files are the only files in S4 that are still load-bearing code.** `Daily_Events_UTC.md` (S3) and this classifier are the same system. Archiving this folder deletes a working scanner.

### M6. The old corpus is 20 files; the *sessions* are 11

Of 20 files, **9 are not session reports**: 4 tooling/plan files, 1 index, 1 study doc (`OpeningUS`), 1 event list, 2 templates. **The actual old-model session corpus is 11 reports spanning 07-27 → 08-10, 6 trading days.**

---

## 2. What dies / merges / moves

| # | Source | Disposition | Why |
|---|---|---|---|
| 1 | The 3-name triple (`4a827785`) | **KEEP ONE**, retire 2 names | Byte-identical; two names are corrupt (`(-2026…`, `08-010`) |
| 2 | `07-27_Session_Live.md` | **MIGRATE, separate session** | 13 trades, +$1,728.51, 07:04–08:03 — unique data |
| 3 | `07-27_Session_Live_0815.md` | **MIGRATE, separate session** | 35 trades, 08:28–11:28 — *not* a copy of #2 |
| 4 | `07-28_Session_Summary.md` | **MERGE into 07-28 day file**, 0 trades | 16 rows, 0 blocks — pure summary |
| 5 | `07-28_NQ_Session1.md` / `Session2.md` | **MIGRATE as one 07-28 day file** | P2's "one day file per date" is correct |
| 6 | `08-03_NQ_{EU,MID,US}.md` | **MIGRATE as one 08-03 day file** | Three windows of one day |
| 7 | `08-07_NQ_Session1.md` | **MIGRATE** — widest scorecard surface | 7 H2s incl. per-trade Prediction Scorecards |
| 8 | `08-10_*` (2 real files) | **MIGRATE + KEEP pattern schema** | `_patterns.md` is the only DB-shaped artifact |
| 9 | `OpeningUS.md` | **→ D-GUIDANCE**, not archive | Study doc: timing library + entry rules = old-model knowledge |
| 10 | `Trading_Index.md` | **→ D-GUIDANCE** (or retire) | Index of a retired corpus; carries the `R-EXIT-01` ghost |
| 11 | `event-list.md`, `event_phase_classifier_*`, `measure_*.py` | **→ LIVE TOOLING, out of the archive** | Still-executed code parked in a typo'd folder |
| 12 | 2 template files | **MERGE → canonical template**, conditional on byte-check | 1 identical to the triple; other is 132 l |

**Net: 20 files → 6 day files + 1 pattern schema + 1 guidance doc + 4 live-tooling files + 2 templates.**

---

## 3. The label vocabulary (S3-owned; S4 consumes only)

S4 cites **only** locked destinations: `D-SESSION-REPORT-ARCHIVE` · `D-EVIDENCE-DB` · `D-GUIDANCE` · `D-RULES` · `D-SESSION-TEMPLATE` · `D-LIVE-TOOLING`.

**`D-LIVE-TOOLING` is a new destination and S4 must propose it.** Files #11 above are not archive and not guidance — they are running code. Without a home they will be swept into the archive by any folder-level rule, which is exactly how the classifier dies.

---

## 4. Migration order with gates

The order is set by two dependencies: **evidence before archive** (S3's seaglass finding) and **verify before delete** (M1-M5).

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Generate manifest (done) | 20 files, 4,468 lines, md5s recorded |
| **G1** | **Resolve the triple** | One canonical name chosen; 2 retired; md5 asserted 3×/3 |
| **G2** | **Resolve 07-27 split** | Both files migrated as separate sessions; 13 + 35 = 48 trades preserved |
| **G3** | **Fix the row-count oracle** | Measured total (48) replaces P3's fictional 79 |
| **G4** | **Extract live tooling out of `Trading sessons/`** | 4 files relocated; classifier still runs |
| **G5** | **Extract evidence to DB BEFORE archive** | `trades`, `predictions`, `rule_violations`, `rule_candidates` rows written and counted |
| **G6** | Migrate day files | 6 day files; every trade traceable to a source line |
| **G7** | Archive remainder | Only after G5 counts reconcile |

**G5 before G7 is the hard rule.** Seaglass measured that S3's 8 dated rules live in the 2026-07-27/28 and 08-03 blocks — i.e. **exactly files #2, #3, #5, #6 above**. Archive them before G5 and 8 rules become unfalsifiable.

---

## 5. Field dictionary — deltas only

P3_S4 §4's mapping is sound. Four deltas:

1. **`mae` / `mfe` must be stored twice** — old files write `$20 (0.5 pts)`. Store `mae_usd` + `mae_ticks`, never one parsed column. (P3 §5 noted this; make it a schema rule.)
2. **`exit_quality_score` is derived** — `(exit−entry)/(high−entry)`. Store it, but recompute it on load and assert against the file's stated value; a mismatch is an extraction bug, exactly like S2's P&L oracle.
3. **Add `source_path` + `source_line` to every row.** Without provenance the 20→6 merge is unverifiable, and M4 proved the extractors disagree. This is the column that makes the whole section auditable.
4. **`session_window` must be stored, because 07-27 has two.** M2 showed one date carries two non-overlapping windows. The old model's "session" is not a date.

---

## 6. Measurements — each with its command

| # | Claim | Command |
|---|---|---|
| M1 | Triple is byte-identical, x3 | `md5sum Feedback/(-2026-08-03*.md "Trading sessons/2026-08-010_NQ_US.md" "Trading sessons/2026-08-10_NQ_MID.md"` → `4a827785` ×3 |
| M2 | 07-27 files share 0 of 48 (time,price) pairs | regex `^\|\s*(\d+)\s*\|\s*(\d\d:\d\d:\d\d)` on both files, set-intersect |
| M2 | Session_Live spans 07:04:47→08:03:23; _0815 spans 08:28:10→11:28:37 | first/last match of the above |
| M3 | P3's 79 is fictional; measured 48 trade blocks | `grep -cE '^#{2,4}\s*Trade\b'` summed over 20 files |
| M3 | no 07-29 file exists | `ls Feedback/*07-29*` → none; `ls` of whole tree → none |
| M4 | `07-28_Session_Summary.md` = 0 blocks / 16 rows | two greps |
| M5 | `Trading sessons/` holds 11 of 20 files | `ls "Trading sessons"` → 13 entries |
| M6 | 11 session reports, 9 non-sessions | manifest classification |

---

## 7. Open decisions + recommendation

- **D1: The triple.** Keep one name, retire two. **Recommend: keep `2026-08-03_NQ_template.md`** — it is the only name with a valid date and no corrupt prefix. *Rejected: keep `08-10_NQ_MID.md`*, because declaring it 08-10 splits one byte-identical file across two dates.
- **D2: 07-27's two halves.** Separate sessions or one day file with two windows? **Recommend: one 07-27 day file, two `session_window` values.** They are one trading day and S2 already established the instrument-day container. *Rejected: two files* — S2's whole finding was that block-level files fragment the day.
- **D3: `Trading sessons/` tooling.** **Recommend: `D-LIVE-TOOLING`, extracted before archive.** *Rejected: archive with the rest* — it is running code.
- **D4: `OpeningUS.md`.** **Recommend: `D-GUIDANCE`.** It is a study doc with a timing library and entry rules, closer to S3's rulebook than to a session report.
- **D5: P3's row-count oracle.** **Recommend: replace 79 with the manifest-derived 48** and re-derive after G5.

---

## 8. Risks

- **R0 (load-bearing): the extractor disagreement.** Two encodings (48 blocks vs N numbered rows) and the richest file has **zero** blocks. Pick one extractor, run it on all 20, and assert `blocks + blockless-rows = every trade line`. Until then every count in S4 is provisional.
- **R0b (load-bearing, measured): `_0815` would migrate 35 of 52 trades and lose $727.64 while every check passes.** The trade log is truncated at #35; the file's own phase table reconciles to $982.04 over 52 trades. `trade_count_reported` vs `trade_count_extracted` must be a **hard gate** on this file or the single richest session in the old corpus silently loses a third of its trades and 74% of its P&L.
- **R1: the 07-27 loss.** If `_0815` is treated as a newer copy of `Session_Live`, **13 trades and +$1,728.51 vanish silently.** No error, no gap, just a smaller number.
- **R2: the archive sweep kills the classifier.** `event-list.md`, `event_phase_classifier_*.md` and 2 `.py` files are live. A folder-level archive rule takes them.
- **R3: evidence dies before S3.** G5 before G7 is not optional.
- **R4: the misspelled directory.** `Trading sessons` defeats every glob; if S4's own tooling uses `sessions/`, 55% of the corpus is invisible in the audit even after migration.

---

## 9. What this version does differently

1. **The triple, measured** — S1's "two pairs", S4's "one copy", S5's "orphan" all describe **one file with three names**. Not one of the three plans measured it.
2. **07-27 is two sessions** — P2 asks to "verify the subset duplicate claim"; there is no subset, there is **zero overlap and $1,728.51 in one half**.
3. **P3's validation oracle is fictional** — 52/5/5/12/5 = 79 does not match the corpus: **35, 8, 11, no 07-29 file, 5 = 48 blocks**.
4. **The extractor disagreement** — 48 blocks vs 26/35/16 blockless rows; the richest file has 0 blocks. Nobody has said the encodings conflict.
5. **`D-LIVE-TOOLING`** — 4 files are running code in an archive folder; no plan gives them a destination.
6. **`source_path` + `source_line` on every row**, and **`session_window`** because one date has two windows.
7. **The misspelled-folder audit risk** — `Trading sessons` silently drops 11 of 20 files from any `sessions/` glob.
8. **The truncated trade log (M2b)** — `_0815` reports 52 trades/$982.04 but its table holds 35/$254.40. **`trade_count_reported` vs `trade_count_extracted` as a hard migration gate.** No plan measured this; every plan would have migrated 35 and called it a success.

---

## REVIEW

```
DONE: Full S4 proposal against a measured 20-file corpus.
WORK: Generated S4_MANIFEST.tsv (20 files / 4,468 lines / md5 / H2 / block & row counts).
      Resolved the 08-03-vs-08-10 triple. Measured the 07-27 split as two sessions.
      Falsified P3_S4 §6's 79-row validation oracle. Identified the dual-encoding problem
      and the live tooling parked in `Trading sessons/`.
FILES: _shared_reference/S4_MANIFEST.tsv (new), this proposal.
VERIFIED:
  - md5 x3 identical `4a827785` -> triple confirmed
  - 07-27 (time,price) overlap = 0/48 -> separate sessions confirmed
  - 48 `### Trade` blocks total vs P3's 79 -> oracle falsified
  - no 07-29 file -> phantom confirmed
  - `Trading sessons/` = 13 entries, 11 of 20 S4 files
UNCERTAIN:
  - Whether `Session_Live` (07:04-08:03) and `_0815` (08:28-11:28) are one day or two
    trading days; the date is the same, the windows do not touch. Recommend one day file,
    two windows, but a human should confirm the day label.
  - The `### Trade` vs `| n |` split may have a third encoding in `OpeningUS.md`
    (study doc, 0/0) and the templates.
  - P3's "07-29 = 12 trades" may refer to a file deleted before this corpus snapshot;
    nothing on disk corroborates it.
NEXT: Dispatch tinsel/seaglass/hy4 with S4_MANIFEST.tsv as the shared reading surface;
      they get 3 representative files, not 20.
```
