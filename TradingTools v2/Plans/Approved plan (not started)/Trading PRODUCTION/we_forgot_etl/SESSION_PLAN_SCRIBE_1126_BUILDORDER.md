# SESSION PLAN — Scribe/11-26 Reconciliation & Build Order

**Written:** 2026-12-08 UTC · **Status:** planning only; one patch already landed (`scribe_pro.py` fragment mode)
**Scope:** everything discussed this session that touches the Production plan. Nothing here re-opens a
frozen S1–S6 decision; it records *deltas* and *sequencing* only.

---

## 0. Answer first: `--index` vs `--raw` (there is no `--index`)

**MEASURED** — `grep add_argument scribe_pro.py` returns exactly four mode inputs:

```
--inbox <file> --lock HH:MM     # Hermes-verified deduction; Bonsai FORMATS + FILES only
--raw "<words>" --lock HH:MM    # user's words only; Bonsai QUERIES + DEDUCES + FORMATS + FILES
--auto-grid                     # pure-Python CSV dedupe; Bonsai files trade rows only
```

**There is no `--index`.** Your question described the split correctly, but the two names are
`--raw` vs `--inbox`, not `--raw` vs `--index`:

| | `--raw` | `--inbox` (what you called "--index") |
|---|---|---|
| What Bonsai receives | **user's words only** (no Hermes note) | **a curated note written by the main model** |
| Who queries the tape | Bonsai runs `_raccoon_query.py` itself | nobody (POST-SESSION) or the inbox already carries it |
| Who deduces (status/levels/scenarios) | **Bonsai** — `[subjective-unproven]` | **nobody — already deduced by Hermes**, inbox is authoritative |
| Bonsai's job | query → deduce → format → file (3 calls) | format → file (no cross-check, no recompute) |
| Server profile | `thinking` (reasoning ON) | `bulk` (reasoning OFF, ~59s) |
| Turns from main model | ~4 (writes a tiny trigger only) | ~4 (writes the inbox) |

**So: yes, your mental model is right** — `--raw` gives Bonsai everything and it reasons; `--inbox`
is the curated path where the main model did the deduction and Bonsai only transcribes. The name
"--index" does not exist; if you want one, it would be a *rename* of `--inbox`, not a third mode.
**Recommendation: don't add `--index`.** Two modes map to the two trust levels the plan already
defines (script/Hermes-authored = dedupe-and-file; model-authored = query-and-deduce). A third name
would just confuse the S2 `record_class` mapping.

> Note: `scribe_bridge.py` (legacy v0) has neither flag — it is the JSON-bridge predecessor, kept
> for reference only. Do not document it as a mode.

---

## 0b. `auto_grid()` — is it still necessary? **NO. It is redundant.** (MEASURED)

**Your instinct is correct.** There is already a mature script that does strictly more:

`TradingTools/etl/trades_report/csv_to_index_md.py` (**935 lines**) already:
- parses the NinjaTrader Grid CSV (timestamps already UTC — **no conversion**; the legacy -1h 'BST->UTC' shift is rejected per erratum 2026-12-10; `clean_money` handling `($615.16)`)
- computes ticks, P&L, duration, **MAE/MFE**, potential-2min, exit-timing-quality
- dedupes by **fingerprint `(entry_time, entry_price, exit_price, direction)`** — better than
  `auto_grid()`'s entry-time key and equal to LIMITATIONS §2's "don't key on trade number"
- merges into Markdown **preserving manual edits** (grades, rules, notes, patterns)
- `--commit` pushes to `perf.db` via `migrate_index_md.py` → `commit_trades.py`
- emits a **richer 21-column row** than scribe's 6-column `trade` template

| | `auto_grid()` (scribe) | `csv_to_index_md.py` (etl) |
|---|---|---|
| Parses Grid CSV | ✅ (entry time only) | ✅ (21 cols + enrichment) |
| Dedupe key | entry time | **fingerprint (4-field)** |
| MAE/MFE/ticks/duration | ❌ | ✅ |
| Preserves manual edits | ❌ | ✅ |
| Writes DB | ❌ (deliberately) | ✅ `--commit` |
| Output | 6-col `trade` fragment → Bonsai body | `Trading_Index.md` + 21-col table |

**Verdict: `auto_grid()` is legacy duplication.** It exists because scribe predates the ETL
package. Once you run the scripts first (your workflow), `auto_grid()` has nothing to add —
`csv_to_index_md.py` has already parsed, deduped, and enriched.

### But there IS a real difference — target file, not capability
- `csv_to_index_md.py` writes **`Trading sessons/Trading_Index.md`** (the cross-session index).
- scribe/plan writes **`miniend/reports/YYYY-MM-DD_NQ.md`** (the S2 day file).

They are **different destinations for different grains.** So the correct move is not "delete
`auto_grid()` and use the ETL script" — it is:

> **Retire `auto_grid()`'s CSV parsing; point the ONE remaining CSV→rows path at the S2 day file.**
> Either (a) `csv_to_index_md.py` gains a `--session-md <path>` sink, or (b) the S2 importer
> (S4 fill census) consumes `Trading_Index.md`. Do NOT keep two CSV parsers.

### And if `auto_grid()` survives in any form
**Yes — it must emit the post-script format**, i.e. the 21-column row `format_trade_row()` produces
(session_id, trade_num, entry, exit, direction, prices, ticks, pnl, exit_type, duration,
mae, mfe, potential_ticks, potential_pnl, max_adverse, exit_quality, grade, rules_followed,
rules_violated, notes) — **not** scribe's 6-column `| # | Dir | Entry → Exit | Time | Exit | P&L |`.
Two formats = the drift that produced 11-26's 4 P&L sign styles. One row shape, one owner.

**Status of this decision:** proposed, not implemented. Recommend: **retire `auto_grid()`, keep the
ETL parser as the single CSV authority, add the S2 sink.** This is a *decision*, so it belongs in
the production plan (see §5, Step 0b), not a silent scribe edit.

---

## 1. What changed *this session* (implemented, verified)

### 1a. `scribe_pro.py` → append-only fragments (S2 N1 alignment) ✅ DONE
- Removed in-place patching of the session `.md`; now writes `journal/<date>/<HHMMSS>_<kind>.md`.
- Dedupe in `auto_grid()` reads session doc **and** all fragments (proven: a fragment-declared
  trade was skipped, only the new row staged).
- Staging dotfiles (`.scribe_state.json`, `.auto_grid_new_trades.csv`, `.auto_grid_inbox.md`) moved
  from the module folder to `<session>/.scribe/`.
- Compile OK; residual "patch {session}" directives = none.
- Backup: `scribe_pro.py.bak-pre-fragment`. Doc: `docs/SCRIBE_FRAGMENT_PATCH.md`.

**Still open from 1a:** nothing renders fragments into the day file — that is S2's renderer (step 8).
Until then fragments accumulate as files; this is the intended, safer intermediate state.

### 1b. User's Part-1 idea (NOT done — needs doing in production) ⬜
"Me save CSV → me run scripts → **main model gets the formatted trades**."
This means: `auto_grid()` should emit the formatted Markdown `trade` fragment **itself in Python**,
and Bonsai be invoked only for observation/prediction/lesson *prose*. Aligns with S5 D3 + S2
("trades: script"). ~40 lines. **Sets the S5 scripts-extract boundary → do before S5.**

---

## 2. 11-26 — how it works, what's different, what we must address

### 2a. How it works
`testing_trading-11_26/` is a live practice session where **scribe_v1 ran alongside trading**.
Template files are **byte-identical** to 11-25 (verified `diff -q` → silent), so 11-26 did not
invent a new structure — it inherited 11-25's and then scribe *appended* to the session doc.

### 2b. What is actually different (MEASURED)

| | 11-25 | 11-26 |
|---|---|---|
| Template files | same | **same (byte-identical)** |
| `2026-11-XX_NQ_EU.md` lines | 182 | **465** |
| Prediction blocks | 4 | 6 recorded (3 scored, 3 pending) |
| Observation blocks | 0 | **~14** ("🕕 … Observation logged") |
| Trade rows in doc | 16 (13 real) | 46 grep hits (40 real fills) |
| Net / win rate | +$2,432.92 / 76.9% | **+$3,518.56 / 62.5%** |
| Scribe artifacts present | none | `.auto_grid_*`, `.scribe_state.json`, **5× `.bak-pre-*`** (168 KB) |
| Extra docs | none | `HANDOFF.md` (29 KB), `pattern_0915_0922.note.md`, duplicate module copies |

**The real value of 11-26 is evidence density**, not structure: 14 locked-read observations +
full MAE/MFE per trade. That is more reconstructable than 11-25.

### 2c. Defects scribe introduced into 11-26 (MEASURED)
1. `🔍 REVIEW DUE — handoff #6` banner sits **above** the H1 (line 1).
2. `### Prediction #1 — 06:55` whose body says `Locked read @06:48` — **mislabelled heading time**
   (the 06:48 block and its 06:55 confirmation are distinct, but #1's title carries the wrong time).
3. **Empty placeholder blocks**: `Lock 06:55 / User's read: "N/A" / Locked read: N/A`.
4. **P&L sign drift**: `+$209.84`, `-$515.16`, `$174.84`, `($245.16)` all in one table — not
   machine-safe (net still sums correctly).
5. Trailing `[subjective-unproven]` on nearly every block — prompt artefact, not template.

### 2d. What we must address to fit the new plan
| # | Issue | Owner / where |
|---|---|---|
| A | 40 fills **not in S5's 504 census** (S5 counted 11-24 + 11-25 only) | **S4 census** — parse the 3 Grid CSVs, confirm `Entry time` date = 2026-11-26 (export stamps are 12-07/08, so a date check is mandatory), then extend census |
| B | ~14 observation blocks are unowned evidence | **S2** block content → `prediction`/`review`/`signs_missed` |
| C | Defects 2c-1..5 must NOT be copied into fragments | new patched scribe already prevents 2c-1/2c-3/2c-4 at the write level; 2c-5 is stripped by template |
| D | Debris (5 `.bak-pre-*`, dotfiles, duplicate modules) | delete on archive; new scribe no longer produces `.bak-pre-*` |
| E | `HANDOFF.md` is an miniend/evidence/instruction binary | split: operational content → `scribe_v1/OPERATING.md`; trading state → S2 day header; discard stale "dev CLOSED" directives |

**Disposition of 11-26:** *"same template, new fills + new observation corpus."* Skip template work
(identical); add fills to S4 after date-check; migrate observations as S2 block content.

---

## 3. Scribe v1 — what's different, what to address

### 3a. What it is
Bonsai-27B (local, free, PrismML fork `prism-b12178`) note clerk. Hermes writes a tiny brief →
Bonsai runs `-t file,terminal` (3-call budget) → formats → files. **Scripts own verification; the
model transcribes.** One write per call; no DB, no delete, no commit.

### 3b. What changed this session
Fragment write-mode (§1a). Formatting is still inside Bonsai — which is the source of §2c defects.

### 3c. The 6 LIMITATIONS — and why they are NOT scribe's job (user decision, confirmed correct)
| LIMITATIONS | Owner in plan | Scribe fix? |
|---|---|---|
| §1 date filter prose | S5 G2b parses `Entry time` | ❌ |
| §2 dedupe = trade number | S5 G2b key `(source_path, Trade number)` | ❌ |
| §3 dotfiles beside module | **DONE this session** (`.scribe/`) | ✅ done |
| §4 no DB integration | S3 governed import | ❌ |
| §5 3-tool budget prompt-level | S2 fragment write; fewer calls | ❌ |
| §6 review cadence manual | S2 lifecycle slots | ❌ |

**Confirmed: leave §1,§2,§4,§5,§6 alone.** Production scripts absorb them. Only §3 was free to fix
and it is now fixed.

### 3d. What must be addressed in production for scribe
| # | Item | When |
|---|---|---|
| S1 | **Formatting split**: `auto_grid()` emits `trade` fragment in Python; Bonsai only writes prose (§1b) | **before S5** (sets scripts boundary) |
| S2 | **Fragment renderer**: S2 N1/N12 build — merge `journal/<date>/*.md` → day file | S2 step 8 |
| S3 | **Inventory scribe**: add `scribe_v1/` to S5 scripts census (797 lines; class = *live block producer*, not a template) | S5-G0 |
| S4 | **HANDOFF split** (§2d-E) | S2 or archive time |
| S5 | **`--index` naming**: do NOT add; map `--inbox`→`record_class=deduced`, `--raw`→`record_class=model-inferred` in S2 | S2 field dictionary |

---

## 4. Scripts involved (the full inventory touched by this session)

| Script / file | Role | Status |
|---|---|---|
| `scribe_v1/scribe_pro.py` | main scribe (all modes) | **patched → fragments** ✅ |
| `scribe_v1/scribe_bridge.py` | legacy v0 JSON bridge | untouched; reference only — NOT a mode |
| `scribe_v1/scribe_pro_prompt.md` | byte-stable filing templates | untouched |
| `scribe_v1/OPERATING.md` | operating contract + mode contract | needs HANDOFF merge (§3d-S4) |
| `scribe_v1/LIMITATIONS.md` | 6 deferred items | §3 now done; others stay as-is |
| `query-ai-scripts/_raccoon_query.py` | locked tape read (Bonsai calls it in `--raw`) | unchanged; S5 D3 says **do not** add CSV parsing here |
| `migrate_index_md.py` | governed md→DB import | the only DB path (LIMITATIONS §4) |
| `scribe_v1/*.bak-pre-*` | backups | delete on archive; no new ones produced |
| duplicate `scribe_*` in `testing_trading-11_26/` | stale copies | delete |

---

## 5. Build order — where this section slots

The **canonical order is unchanged** (`MANIFEST.md` / `HANDOVER_PHASE6.md:72`):
`S5 scripts-extract → S4 fills → S3 evidence → S1 tree → S2 report → S6 skills`.

**Where the scribe/11-26 work lands in that order:**

```
STEP 0  (BEFORE production starts — now)
  └─ DONE: scribe fragment write-mode                         ✅
  └─ DO:   formatting split (§1b / §3d-S1) — sets S5 boundary
  └─ DECIDE: retire auto_grid(), one CSV parser (§0b) — sets S4 boundary

S5-G0  scripts extract
  └─ + add scribe_v1/ to scripts census (§3d-S3)
  └─ + ADD 27 etl/ scripts to scripts census — 0% were named (docs/ETL_CENSUS_MISSING_FROM_PLAN.md)
  └─ + FIX: extract scripts BEFORE the archive sweep removes the live scribe

S4     fills census
  └─ + add 11-26's 40 fills AFTER date-check (§2d-A) → census 504 → 544

S3     evidence → DB before archive
  └─ scribe rows stay md; migrate_index_md.py is the only DB path

S1     tree + DB root canon
  └─ day-file / journal/ grain implemented here

S2     report prototype ← SCRIBE RENDERER LANDS HERE (step 8)
  └─ + fragment renderer (§3d-S2)
  └─ + observation blocks → prediction/review/signs (§2d-B)
  └─ + record_class mapping for --raw/--inbox (§3d-S5)
  └─ + HANDOFF split (§3d-S4)

S6     skills
  └─ no scribe change (model-level constraints, ladder is backstop)
```

### Recommendation on *when* to address this section
- **Do Step 0 before production** (formatting split) — it defines the S5 scripts boundary, and
  doing it later forces a re-cut of S5's extract. This is the only true *pre*-requirement.
- **Everything else is additive to the existing gates** — S5-G0, S4, S2 each absorb their item
  without reordering. **No gate order changes.** The `--index` question is a *naming* decision,
  not a build step.
- **Hard deadline:** fragments must be rendered before the day file is canonical. The fragment
  *writer* is already done, so this deadline is met with slack; the *renderer* is S2 step 8.

---

## 6. What I forgot / you may have meant (added from the session)

1. **`--index` does not exist** — answered in §0 (rename `--inbox` only if you want it).
2. **The date-check is non-negotiable** for 11-26's CSVs: exports are stamped 2026-12-07/08 but the
   session is 11-26. Per S5 §2.3 "filename = export timestamp, never session date", the entries must
   parse to 2026-11-26 before joining the census — otherwise 40 wrong-date fills pollute S4.
3. **Duplicate module copies** in `testing_trading-11_26/` (scribe_pro/bridge/prompt) are stale
   ringers — `scribe_v1/` is the single home (README line 3). Delete.
4. **`HANDOFF.md` must never be scribe's `--session` target again** — it was a self-inviting append
   file; the model treated it as the feedback sink. Always pass the session fragment path.
5. **The measured saving (~24–26 turns, ~78%)** in HANDOFF Part 1 is a real metric worth keeping —
   move it into S2's evidence or OPERATING.md, not the day header.
6. **Bonsai server profile by mode** (fact #215): `bulk` for `--auto-grid`/`--inbox`, `thinking` for
   `--raw`. Unchanged by this session; the fragment patch does not alter server profiles.
7. **Bonsai trust** (fact #164): T2/T3 in-place-edit trust is *broader* than scribe needs — scribe
   stays additive-only (one new fragment). Do not widen it for this work.

---

## TL;DR

- **`--index` doesn't exist** — it's `--raw` (Bonsai deduces) vs `--inbox` (main model deduces,
  Bonsai transcribes). Your mental model was right, the name was off.
- **`auto_grid()` is redundant** — `etl/trades_report/csv_to_index_md.py` (935 lines) already parses,
  dedupes by 4-field fingerprint, enriches with MAE/MFE, and commits to DB. Retire `auto_grid()`'s
  parser; keep ONE CSV path; if it survives, it must emit the 21-column post-script row, not scribe's
  6-column format.
- **11-26** = same template, +40 fills, +14 observations; add fills to S4 *after date-check*, migrate
  observations to S2 blocks, skip template work.
- **Scribe** = fragment writer patched ✅; formatting split is the one pre-production task; the rest
  is additive to S5-G0 / S4 / S2.
- **Build order unchanged.** Insert this work as Step 0 (formatting split + auto_grid decision) +
  additive items on S5-G0, S4, S2. Hard deadline (render fragments) sits at S2 step 8 — already
  satisfied on the writer side.
