# APPROACH — Gather → Prototype → Harden → Sections (2026-12-10, owner preference adopted)
## Decision: NEITHER pure option. Prototype-first, but only after a gather-and-strip pass.
## Section-by-section completion comes SECOND, hardened against prototype contracts.

Status: APPROACH PLAN. Supersedes the phase order in `PROPOSAL_RAW_FILES_TO_DB.md` §6
and `MASTER_BUILD_PLAN.md` §4 where they conflict. Nothing built by this document.

---

## 1. Why not the two pure options

**Not "develop each S section individually until done" first.** The S-finals were
written *against* legacy implementations, so completing a section in isolation
imports that legacy wholesale — the BST→UTC shift nearly rode into v2 exactly
this way (it sat in `we_forgot_etl` as "proven math to preserve untouched").
Other legacy mechanics waiting to ride in the same way: `Trading_Index.md` as
the mutable source of truth, `auto_grid()`'s duplicate CSV parsing, query
tools that only print tables, hardcoded absolute paths, `csv_to_index_md
--commit` bypassing the review gate. Section-first discovers these at
integration time — the most expensive moment.

**Not "big-bang prototype" on unstripped copies either.** A prototype built on
raw legacy copies inherits their paths, printing, offset bugs and DB writes,
and then "proves out" the wrong thing. Stripping the *obvious* legacy layer
during gathering is cheap (these scripts are small) and is what makes the
prototype evidence trustworthy.

## 2. The sequence

### Step 0 — GATHER (copy, never cut; foundation completion)
Get every relevant script into its ONE canonical v2 home (map in §3), copied
from v1 — v1 stays untouched archive until the delete gate (P4.2). Deliverable
learned from P1.1's gap: a **signed register**, one row per script:
`keep-mechanics / strip-before-prototype / reference-only / waived`, with the
reason. This closes the known holes (`run_daily.py` uninventoried; scribe has
no v2 home yet — `v2/miniend/` holds journal/reports/rules/template but no
scripts folder).

Strip during gather ONLY the obvious legacy layer (§4) — no redesign yet.
Scripts must still behave identically where behaviour is correct (fingerprint,
fingerprint-merge, `--replace`).

### Step 1 — PROTOTYPE (one thin vertical slice, golden 11-26)
Run the whole chain end-to-end on ONE session, thin but real:
`Grid CSV → one parser (UTC as-is) → measurement pack (scriptable core) →
template builder → typed fragments (trade fragment script-written; scribe
only for creative slots) → ONE reviewed JSON → commit to a TEST perf.db copy →
rendered day MD`. Acceptance, all measured:
copy count of unique trades == 40; summary P&L == CSV `Cum. net profit`
(+$3,518.56); re-run is a no-op (`--replace`, fragment dedupe by fingerprint);
rendered MD grep shows each trade once; `--probe` fingerprint unchanged.
Prototype uses the 11-26 format *provisionally* — it does not need, and must
not wait for, the formal-format sign-off that gates bulk (P3.1/P2.3).

The prototype's real output is a **contract set**: row dict shape, fragment
header fields, reviewed-JSON schema, commit behaviour. Everything after this
step is built to those contracts instead of to legacy behaviour.

### Step 2 — HARDEN per script group (strip deeper, against the contracts)
In dependency order: query-lib dissection (`_raccoon_query` returns rows, thin
CLI) → template builder extraction → scribe split behind unchanged CLI +
auto-grid pre-formatted rows + bridge retirement → migrate/review/commit
cleanup (OPEN_ISSUES #2 bugs executed-or-fixed) → `session_startup` contents
replaced. Each group lands only when the golden slice still passes (regression
= the prototype IS the test).

### Step 3 — SECTIONS individually (now safe)
With contracts frozen, complete S2 renderer (P3.4), S4 corpus migration
(P2.3), S3 evidence→DB (P3.2, on your hold lift), S5 census close, S6 skills —
each section finished on its own merits, but against prototype contracts, so
integration surprises are already spent. Bulk ingestion (all sessions,
`--replace`, census reconciliation incl. the 481/484/504 tangle in
OPEN_ISSUES #4/#14) happens here, sample-first rule intact (fact #232).

### Step 4 — RULES LAST, then delete gate
Rules files move last (revision in progress); region-targeted counters after.
P4.2 delete gate only after rollback proof + ~77-gate coverage audit (OPEN_ISSUES
#15/#16) — unchanged, this approach does not weaken it.

## 3. "One place" — canonical homes (copy targets, not one junk folder)

| Group | Canonical v2 home | Contents |
|---|---|---|
| Parser + template builder + migrate/review/commit | `TradingTools v2/etl/trades_report/` (exists) | `csv_to_index_md` mechanics → parser+builder; `parse_grid_csv` reference-only |
| Bar queries / pre-session | `TradingTools v2/scripts/live/query-ai/` (exists) | `_raccoon_query` lib + CLI wrapper, `session_startup` |
| Scribe runner | **NEW** `TradingTools v2/miniend/scripts/scribe/` | `scribe_pro.py` + prompt (T1), split per mode in Step 2 |
| Session artefacts | `TradingTools v2/miniend/{journal,reports,rules,template,evidence}/` (exist) | fragments, rendered day files, evidence JSON |
| Shared paths | `TradingTools v2/_paths.py` | every absolute path, only here (P1.2 rule) |

## 4. Strip list (legacy mechanics out; useful mechanics kept)
**Keep (the mechanics worth optimising):** `clean_money` incl. `($615.16)`;
4-field fingerprint dedupe/merge; `enrich_exit_quality` 15s-bar math;
`format_trade_row` ordering/subtotals/summary; manual grade/notes/pattern
preservation on merge; `_raccoon_query` bar computations (overnight/VWAP/
hourly); `commit_trades --replace`; fragment staging + `--lock` + `--dry-run`;
byte-stable templates.

**Strip in Step 0:** BST −1h offset (`parse_grid_csv`, `config.yaml:11-12`);
hardcoded absolute paths → `_paths.py`; duplicate CSV parsing
(`auto_grid`'s parser, `parse_grid_csv` as entry point); state dotfiles beside
module → `<session>/.scribe/`; trade-number dedupe → fingerprint.
**Strip in Step 2:** print-table query APIs → return dicts (thin CLI kept for
scribe `--raw`); `Trading_Index.md` as mutable target → fragment sink;
`csv_to_index_md --commit` shortcut; `scribe_bridge.py` v0; emoji/human
formatting inside libraries (UnicodeEncodeError source); DB writes anywhere
except `commit_trades`.
**AI-usage shape after stripping:** every script = importable function
returning dicts/rows + thin CLI; deterministic; dry-run where it writes;
zero model turns for mechanics; failures exit non-zero with the held row named.

## 5. Keeping S-finals honest during the build (the BST protocol, generalised)
Every time a stripped copy reveals a legacy mechanic that an S-final or
`we_forgot_etl` doc endorses: (1) dated **ERRATUM block** in the owning plan at
the relevant section — supersede in place, never silently rewrite frozen text;
(2) `MANIFEST.md` amendment line + recomputed bytes/sha256 for the touched
file (as done for S4, 2026-12-10); (3) matching row in `ETL_ADJUSTMENT_PLAN.md`
/ `ETL_DISPOSITION_PLAN.md`; (4) one line in `REFERENCE_INDEX.md` standing
facts. The frozen *spine* (broker fill = record, DB derived, md authored;
32-rule namespace; 8-section frame) is never errata'd away — only
implementation details are. This is how old implementations stop re-entering
v2 through the plans themselves.

## 6. First concrete moves (in order)
1. **Step 0 register** — list every keeper candidate with keep/strip/reference/
   waive; copy scribe into its new v2 home; strip Step-0 list; `py_compile` +
   `--help`/fingerprint checks per group.
2. **Golden slice run** with existing (stripped) scripts manually sequenced on
   11-26 — proves the chain before Step-2 redesign work.
3. **Then** Step 2 hardening, prototype as regression test throughout.
Formal-format sign-off (issue #13) remains required before Step 3 bulk/render
canonicalisation — the prototype deliberately does not wait for it.

---

## 7. Consideration — Bonsai as builder/tester sub-agent (added 2026-12-10)
Bonsai 27B (local, $0, PrismML fork only — fingerprint `b12178-03ec60072`;
stock llama.cpp cannot load it) IS available for the build, with role limits:
- **Good for:** mechanical strip/copy edits (T2: ≤3 named files per brief;
  T3 two-phase for multi-file), golden-session test transcription, template-
  filling drills, bulk-mode filing tests against TEST copies.
- **Never for:** deciding plan content (briefs must carry the answer, Bonsai
  verifies/executes — it fails briefs that send it into plan files to derive
  intent), DB writes (`.duckdb` hand-edits forbidden; commit path only),
  deletions, git commit/push, or trusted verification — scripts own the
  ladder (`--probe`, py_compile, golden diff, P&L==cum.net) and Bonsai output
  is untrusted until the ladder passes.
- **Modes:** supervised foreground `delegate`/inline for dev tests; detached
  background+notify only for live filing. `bulk` profile for mechanical
  filing/strip work, `thinking` only where deduction is the actual task.
- Cost rule unchanged: Bonsai turns are free but slow (~1–3 min) and VRAM-bound;
  Hermes/main verifies, Bonsai executes. Never block live trading on a build task.

## 8. Consideration — a new S7 section for scribe + one-template (added 2026-12-10)
**Measured gap:** no S-final owns scribe. Grep of S1–S6 + MANIFEST for "scribe"
returns only false hits ("describe", "SELF-REFERENTIAL"); scribe appears only
in `BUILD_STRATEGY` (L5 layer sketch, P1.1 census line) and the later
`we_forgot_etl/SCRIBE_AND_1126_INTEGRATION.md`. The one-template unification is
*partially* owned: S5-G4 merges 7 artefacts into ONE frozen 8-section
`session_template.md`, S2 freezes that skeleton + fragment/day-file container,
S1 tree reserves `miniend/template/` (actualized as `miniend/trading_sessions/`, owner rename 2026-12-11). But nobody owns the live mechanics:
scribe modes, T1/T2/T3 template origins, CSV→builder pipeline, 11-26
divergences (Pre-Session/Phase Schedule/17 observations) vs the 8-section frame.

**Options weighed:**
- **A. Build in v1 → break into pieces → import into v2's organisation.** Live
  workflow untouched, but double work, legacy paths/printing travel with the
  pieces, and the re-import mapping is exactly where mechanics get lost.
- **B. Build directly in v2 → test (golden slice) → update plan → repeat.**
  One home, `_paths.py` from day one, errata applied at the source. v1 stays
  frozen as live/reference until the v2 prototype passes the golden diff —
  B is safe *because* A remains the rollback.
- **C. Rewrite S1–S6 finals to fit a v1-shaped build.** Rejected: reopens
  frozen decisions, churns hashes/gates across six files, spreads scribe
  across S2/S5 so no section owns it — more reorganisation, less clarity.

**Decision: B, with a new section — keep this work all in one place, like scribe.**
v2 is friendly to it: S1 tree already provides `miniend/journal/` (fragments),
`reports/` (day files), `template/`, `evidence/fills/`; S2-N1 append-only
fragments is precisely what scribe's fragment patch implemented; P2.4
`record_class`/`source_layer` fits the fragment header. Known frictions to
resolve in S7: template *origins* (T1/T2/T3, editable) vs S5's generated
canonical `session_template.md` (generated artifact — origins feed it, never
the reverse); `v2/etl/` vs BUILD_STRATEGY's `v2/miniend/etl/` placement.

**S7 shape (1–3 files, born here, promoted when the prototype passes):**
1. `S7_SCRIBE_AND_SESSION_PIPELINE.md` — contracts, gates, canonical homes,
   strip register summary (this folder's APPROACH/PROPOSAL/EXPANSION/MASTER
   become its annexes, not scattered competitors).
2. `TEMPLATES.md` — T1/T2/T3 origin map + the union field table (owner
   sign-off artifact for issue #13).
3. `BUILD_LOG.md` — iteration log: build → test → plan-update cycles, errata
   index (each entry links the S-final erratum it caused).
Promotion: copy S7's three files into `Trading PRODUCTION/` as a frozen
section + MANIFEST amendment/hash only after the golden prototype passes;
until then they live in `Plans to expand/` as the working section. S1–S6
spine untouched; S7 amendments to them go through the §5 erratum protocol.
