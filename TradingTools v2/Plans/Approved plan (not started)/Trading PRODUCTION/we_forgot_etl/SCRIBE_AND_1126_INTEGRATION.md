# INTEGRATION NOTE — scribe_v1 & testing_trading-11_26 → Trading PRODUCTION

**Written:** 2026-12-08 UTC · **Status:** measurement complete, planning addendum (nothing built, nothing moved)
**Source of truth for the build:** `TradingTools v2/Approved plan (not started)/Trading PRODUCTION/`
**This note does not re-open any frozen decision.** It answers the 5 open questions in
`miniend/scripts/Notes.md` and records the two deltas (scribe_v1, 11_26) the plan does not yet cover.

---

## Q1 — Is 11-26 better than 11-25 because a local model processed every trade?

**Answer: NO on structure, YES on evidence density — and the "better" is the model's doing, not scribe's quality gate.**

### Template is byte-identical (MEASURED)
```
diff -q testing_trading-11_25/template_11_25_session.md testing_trading-11_26/template_11_25_session.md  → no diff
diff -q testing_trading-11_25/template_NQ_EU_session.md testing_trading-11_26/template_NQ_EU_session.md → no diff
diff -q testing_trading-11_25/template_NQ_EU_patterns.md testing_trading-11_26/template_NQ_EU_patterns.md → no diff
```
The **template did not change**. 11_26 inherited 11_25's template verbatim. So per Notes.md
item 3: **the structure step in the plan already covers 11_26 — import the data, no new structure.**

### But the *session document itself* diverged from its own template (MEASURED)
| | 11_25 `2026-11-25_NQ_EU.md` | 11_26 `2026-11-26_NQ_EU.md` |
|---|---|---|
| H2 sections | Title · 🎯Predictions · 📊Trades · 📦Summary · 🧠Lessons · 🧭Market log | Title · 🦝Pre-Session · 📅Phase Schedule · 📜Carried rules · 🎯Predictions · 📊Trades · 📦Summary · 📦Lessons |
| Prediction blocks | 4 clean `### Prediction #N` | 6 `Prediction #N` **interleaved with ~14 `🕕 Observation logged` blocks** |
| Trade rows | 16 lines (13 real) | 46 grep hits (40 real fills) |
| Predictions recorded/scored | 4 / 13 | **6 recorded (3 scored, 3 PENDING)** |
| Lines | 182 | 465 |
| Filename | `2026-11-25_NQ_EU.md` | `2026-11-26_NQ_EU.md` |

**Verdict:** 11_26 is *richer* — scribe filed every observation (06:48, 06:55, 08:18, 09:03,
09:07, 09:11, 09:15, 09:42, 09:48 …) with locked bar reads and verbatim trader reasoning, and
it captured full MAE/MFE per trade. That is genuinely more reconstructable evidence than 11_25.
But its **document layout is scribe's output, not the template** — it added sections the template
never had and mislabeled (two `Prediction #2`-style 06:55 duplicates at lines 49 & 57).

### The concrete quality failures scribe introduced (MEASURED, from the file)
1. **Header ordering broken** — line 1 is `🔍 REVIEW DUE — handoff #6`, *above* the H1 title.
2. **Mislabelled prediction header** — `### Prediction #1 — 06:55 UTC` (L49) but its own body reads `Locked read @06:48`. The heading time (06:55) contradicts the lock time in its content (06:48); the 06:48 hypothesis and its 06:55 confirmation (L57) are two distinct blocks, but #1 carries the wrong time in its title.
3. **Placeholder observations** — L82-98 `Lock: 06:55 / User's read: "N/A" / Locked read: N/A` — an empty block filed because an inbox note carried no text.
4. **P&L sign inconsistency** — mix of `+$209.84`, `-$515.16`, `$174.84` (positive with no `+`), and `($245.16)` (parenthesis-negative) in the same table. Net still sums to **+$3,518.56 / 40 trades / 62.5%** correctly, but the cell formats are not machine-safe.
5. **Trailing `[subjective-unproven]` tags** on nearly every block — scribe's prompt artefact, not part of the template.

**Net answer to Q1:** A local model processing every trade did **not** raise structural quality
(the template is unchanged and scribe even violated it). It **did** raise *evidence density*
(observations + MAE/MFE). Both are cheap to get right — see Q3/Q4.

---

## Q2 — Document scribe_v1 and define how it integrates

### What it is (already documented — README/OPERATING/LIMITATIONS exist)
`scribe_v1/` is a Bonsai-27B (local, free) note clerk. Hermes writes a short brief → Bonsai runs
`-t file,terminal` under a **3-tool-call budget** → queries locked tape or reads the Grid CSV →
files one formatted block into the session `.md`. **Scripts own verification; the model transcribes
only.** One write per call; no DB, no delete, no commit.

### Integration decision — where scribe sits in the frozen plan

| Plan section | Relationship to scribe | Action |
|---|---|---|
| **S5** (scripts extract) | scribe is new live scripts the S5 census never saw | Add `scribe_v1/` to the S5 scripts inventory; it is **not** a session template and must **not** be copied into day containers |
| **S2** (day file + block fragments) | scribe writes blocks — the exact unit S2 already models | scribe becomes a **writer of `miniend/journal/<date>/<block_id>.md` fragments**, NOT the day file (S2 N1: live write is the fragment; day file is generated at block close) |
| **S3** (evidence → DB before archive) | scribe's trade rows are the raw material for `trade`/`session_ledger` | Rows stay Markdown; the **governed import** (`migrate_index_md.py --commit`) remains the only DB path — scribe stays out of the trust tier (LIMITATIONS §4) |
| **S6** (skills) | scribe's `[subjective-unproven]` and prompt constraints are model-level, not harness-enforced | No skill change; the verification ladder is the backstop |

**Hard rule to record:** *scribe is a block-fragment producer. It never touches the day file, the
DB, or a session template. Its outputs are validated by the S2 render (idempotent, one-way) before
they become canonical.*

### Its 6 limitations (LIMITATIONS.md) → mapped to plan owners
| # | Limitation | Owner in plan | Disposition |
|---|---|---|---|
| 1 | Date filter is prose, not code | S2/S4 import | Import step parses `Entry time[:10]` in Python; `HELD: date mismatch` |
| 2 | Dedupe key = trade number (renumber risk) | S4 fill census | Key on `(Entry time, Entry price)` |
| 3 | State/staging dotfiles beside module | S2 container | Relocate to `miniend/.scribe/` or scratch — never in a day container |
| 4 | No DB integration | S3 (governed pipeline) | Keep out of Bonsai trust tier (already correct) |
| 5 | 3-tool-call budget is prompt-level | harness | Enforce in wrapper if feasible; ladder is backstop |
| 6 | Review cadence manual (`--count`) | S2 lifecycle slots | Derive `count` from filed-block count in the session file |

**None of these block building.** All six are hardening and all six already have a named home.

---

## Q3 — Can 11-26 be skipped as "same template as 11-25, import data only"?

**Partly. The template matches; the document does not.**

- **Template:** byte-identical → **skip template work.** ✅ (see Q1)
- **Data:** 11_26 holds **40 fills** that are NOT in S5's 504-fill census. S5 only counted
  `testing_trading-11_24/` (31) and `testing_trading-11_25/` (84) — **11_26 is absent from the 15-CSV
  census entirely.** If 11_26's three Grid CSVs are real training fills, they must be added to the
  S4 census before any day file is declared canonical.

  Measured 11_26 CSVs on disk:
  `NinjaTrader Grid 2026-12-07 08-16 PM.csv`, `… 2026-12-08 02-38 AM.csv`, `… 2026-12-08 03-47 AM.csv`.
  ⚠️ These were exported 2026-12-07/08 but the session doc is dated **2026-11-26** — per S5 §2.3
  "filename = export timestamp, never session date", the **entries must be parsed to confirm they
  are 2026-11-26 fills** before they join the 504.

- **Do NOT skip the observations.** The ~14 observation blocks + full MAE/MFE are the single most
  valuable part of 11_26. They belong in S2's `prediction`/`review`/`signs_missed` fields, which the
  plan already defines. Importing "data only" and dropping them loses 283 extra lines of locked
  evidence.

**Recommended disposition:** treat 11_26 as **"same template, new fills + new observation corpus."**
Add its fills to S4 *after* the date check; migrate its observations as S2 block content.

---

## Q4 — scribe_v1 is incomplete; how do its proposals merge with the PRODUCTION scripts?

**scribe's "proposals" are not code — they are the 14 observation blocks and the pattern log.** Merge path:

| scribe output today | PRODUCTION target | Merge rule |
|---|---|---|
| Observation block (locked read + verbatim) | S2 `prediction` / `review` fragment | One block = one fragment (`block_id`); locked bar values become script-set fields, prose stays human |
| Trade rows (Markdown table) | S4 fill census → `trade` rows | Governed import; scribe never writes DB |
| Pattern log (`pattern_0915_0922.note.md`, `template_NQ_EU_patterns.md`) | S2 N-mapping §79 → `reference/pattern-log.md` (cross-session data) | Not a template — a reference doc, per S2's own instruction |
| `HANDOFF.md` inventions | **discard as instructions** | See Q5 |
| `[subjective-unproven]` tags | **strip** | scribe prompt artefact; S2 has explicit `record_class` |

**The one real conflict to resolve before building:** scribe files into a single mutable
`<date>_NQ_EU.md` and *edits it in place* (the `.bak-pre-0347` chain proves repeated in-place
rewrites). S2 N1 forbids exactly this ("two writers on one mutable document during an open position").
→ **scribe must be retargeted to append-only fragments before S2's day file is canonical.** That is
the only change scribe needs; its verification logic (dedupe, no-future-bars, no-op) is already sound.

---

## Q5 — Why did the model use HANDOFF.md as its main feedback file?

**Because HANDOFF.md was the only self-describing "state + instructions" file in the folder, and
scribe's prompt has no target whitelist.**

`testing_trading-11_26/HANDOFF.md` (164 lines before it grew to 29 KB) opens with
*"Trading state, tools and module operating instructions below are complete as of the handoff
moment. New findings during trading get saved to this file, not acted on."* That is a written
**invitation to append** — so the model treated it as the feedback sink. It is **not** a scribe
defect: scribe only writes the file named by `--session`. HANDOFF was that file for part of the run.

**Content audit of HANDOFF.md:**
- **Useful (keep):** Part 1 module map + run commands + the "measured savings: ~24-26 turns (~78%)"
  metric; Part 2 trading-tools state at 07:13 UTC.
- **Stale (discard):** "dev phase CLOSED / do not re-open dev ideas" directives, and any
  "next dev session reviews them" task list — these are **old session instructions**, exactly as
  Notes.md line 19 called out.

**Rule to record:** *HANDOFF.md is not an evidence artifact and never becomes a session fragment.
Its operational content (run commands, module map) belongs in `scribe_v1/OPERATING.md`; its trading
state belongs in the S2 day header. Do not let scribe target it again — `--session` must always be
the session fragment/day path.*

---

## Q6 — The `.auto_grid_*` / dotfile temp mess — is there a better way?

**Yes, and it is already S2's answer: move them out of the session folder.**

Measured debris inside `testing_trading-11_26/`:
```
.auto_grid_inbox.md   633 B
.auto_grid_new_trades.csv  798 B
.scribe_state.json    158 B
2026-11-26_NQ_EU.md.bak-pre-0316  29,641 B
2026-11-26_NQ_EU.md.bak-pre-0323  31,031 B
2026-11-26_NQ_EU.md.bak-pre-0332  33,818 B
2026-11-26_NQ_EU.md.bak-pre-0340  36,011 B
2026-11-26_NQ_EU.md.bak-pre-0347  37,996 B      ← 5 backups, ~168 KB of the same file
```
- **Data files** (`.auto_grid_inbox.md`, `.auto_grid_new_trades.csv`, `.scribe_state.json`) →
  relocate to `miniend/.scribe/` (S2 container, LIMITATIONS §3). Session folders then contain
  **only** the day file + Grid CSVs.
- **`.bak-pre-*` backups** → these are scribe's in-place-write safety net; they vanish once scribe
  writes append-only fragments instead of rewriting the day file (Q4). Delete on archive.
- **Note the duplicate `scribe_bridge.py` / `scribe_pro.py` / `scribe_pro_prompt.md`**: copies of the
  module sit in BOTH `scribe_v1/` (the official home) and `testing_trading-11_26/`. **The 11_26
  copies are stale ringers** — delete them; `scribe_v1/` is the single home (README line 3).

**Archiving rule:** *on session close, archive the day file + Grid CSVs; delete everything else
(`.scribe/`, `*.bak-pre-*`, module copies) — nothing with a leading dot survives into the corpus.*

---

## DELTA SUMMARY — what the PRODUCTION plan is missing (the actionable list)

| # | Gap | Measured fact | Add to |
|---|---|---|---|
| 1 | **11_26 rows absent from S4 census** | S5 counted 504 (11_24+11_25 only); 11_26 has 40 fills in the doc, 3 Grid CSVs on disk | S4 census: parse the 3 CSVs, confirm 2026-11-26 entries, extend census |
| 2 | **scribe_v1 absent from S5 scripts inventory** | `scribe_v1/` (797 lines) is live scripts, not in the census | S5 scripts table: add scribe, class = *live block producer* |
| 3 | **scribe writes the day file, violating S2 N1** | `.bak-pre-0347` chain = repeated in-place rewrites of one `.md` | S2: retarget scribe to `miniend/journal/<date>/<block_id>.md` |
| 4 | **11_26 observation corpus unowned** | ~14 observation blocks + MAE/MFE, ~283 lines of locked evidence | S2 block content: `prediction`/`review`/`signs_missed` |
| 5 | **HANDOFF.md is an miniend/evidence/instruction binary** | Part 1 useful (module map, 78% turn savings), Part 2 state; rest stale directives | Split: OPERATING.md + day header; discard the rest |
| 6 | **dotfile debris / stale module copies** | 5 `.bak-pre-*` (168 KB) + 3 dotfiles + 3 stale module copies | S2 container `miniend/.scribe/`; delete on archive |

**Nothing above re-opens a frozen decision.** Items 1 & 2 are census/scripts additions; items 3 & 6
are "make scribe obey the container the plan already defines"; items 4 & 5 are import routing.
The build order in `MANIFEST.md` stands. Suggested slot: items 1–2 fold into **S5-G0** (scripts extract)
and **S4** (fills census) before any day file is declared canonical; items 3–6 are **S2** container
enforcement, so they land with the day-file prototype, not before.

---

## The answer to "should I start building?"

**Yes — once items 1 & 2 are recorded in the census, nothing about scribe or 11_26 will change the
build order.** The deviations were *content* deviations (extra fills, extra evidence, a rogue
feedback file), not *structural* ones — the template is byte-identical, so the plan's day-file /
fragment model absorbs them without a redesign. Build S5 scripts-extract → S4 fills (now +40) →
S3 evidence → S1 tree → S2 report (scribe retargeted to fragments) → S6 skills, exactly as MANIFEST
says. The `.bak` chain and HANDOFF confusion are cleanup, not architecture.
