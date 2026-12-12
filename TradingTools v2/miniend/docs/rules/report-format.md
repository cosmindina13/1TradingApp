# REPORT RULEBOOK — managing/editing session reports (models + scripts)
## Started 2026-12-11 (owner question at BUILD_LOG 27/28). This book is the ONE
## model-facing law for report FORMAT. Trading doctrine rules are separate and
## still move LAST (MASTER_BUILD_PLAN Phase 6) - nothing here edits rule content.
## Authority on conflict: S1_FINAL > S7 > organiser > LOOP > this book > chat.
## Enforcement lives in stage contracts + fixture tests (code is the teeth);
## this book states each rule, where it is enforced, and its golden example.
## Never restate a number here that code owns - point at the contract instead.

## How small per-session changes enter (the errata process)
1. A session suggests a format tweak -> recorded as a PROPOSED erratum here
   (structural proposals are a side channel, never lessons - TEMPLATES.md).
2. OWNER stamps or rejects. Stamped = breaking-change erratum first (LOOP step 1).
3. The owning stage contract + fixture expectations change in the same burst;
   golden re-baselined ONLY if intentional and evidence-backed, recorded.
4. BUILD_LOG entry cites the rule IDs changed. No model edits format ad-hoc:
   models PROPOSE errata, scripts enforce, owner stamps. One stage per burst.

## RPT-1 Identity & time (enforced: normalize/legacy stages, BUILD_LOG 26)
- ONE canonical session_id end-to-end (entry-date derived, e.g. 2026-11-26_NQ);
  never re-derive a suffix at any later stage. Bare `_NQ_EU` in a day-file title
  is a render label, not a join key.
- UTC literal everywhere, NO timezone conversion. Wall times in renders are the
  HH:MM:SS after the T of the ISO entry/exit_time.
- trade_num is 1..N contiguous after normalize; fingerprints unique (asserted).
- Session folders are ISOLATED: a new date inherits rules/doctrines only,
  never records (trades, CSVs, P&L) from the previous session.

## RPT-2 Sources of truth (enforced: tracer design, BUILD_LOG 25-27)
- Separate at ingestion, unified at render. CSV/Trading_Index dicts = canonical
  CORE trade source for the DB. The <date>_NQ_EU day file is a GENERATED view,
  never hand-edited, never a CORE import source.
- Provenance (filenames, censuses, HELD, tracebacks) lives ONLY in ctx
  (notes/held/rendered) - never inside trade dicts (golden SHAs hash the dicts).
- Golden truth is CSV-derived ($3,518.60 for 2026-11-26; the .56 in old
  literals is stale - never reintroduce it).

## RPT-3 Trades render (enforced: stages/render.py + test_render_trades_stage)
- Columns frozen: # | Entry | Exit | Dir | Ticks | P&L | Pot2m ticks | Pot2m $ |
  MaxAdv2m | ExitQual | Ref. Ref = <session_id>#<trade_num>.
- Formats: P&L signed 2dp; Pot2m $/MaxAdv2m unsigned 2dp; ticks int if integral
  else %g; missing/None numerics = empty cell (never crash, never invent).
- Order = dict order (normalize sorted it); render never re-sorts, never mutates.
- Footer: Total (N trades): <signed 2dp>. Output: miniend/trading_sessions/
  <date>/trades_render.md written by the orchestrator (stage has no sink).

## RPT-4 Predictions wrapper (verified BUILD_LOG 28)
- Prediction dict schema v1: lock_time, window, status, status_note, prediction,
  rationale, key_levels?, scenario?, outcome?, trade_ids[].
- Numbering by (lock_time, input order); duplicate lock minutes are DISTINCT
  blocks (11-26 #1 pending re-check vs #2 committed) - never dedupe by heading.
- Prediction text limit <=15 words (owner update; old reports show <=10).
- Linked rows sorted by trade_num; unknown trade_id -> HELD + warning line;
  a trade shared by 2 predictions is allowed and noted, not an error.
- Facts line is script-computed from dicts (net, W/L counts, exit time@price per
  trade). Verdict/status/outcome prose is owner/Bonsai judgement passed through
  verbatim - scripts verify its numbers, never write its meaning.
- Link confirmation: script checks every candidate trade in one pass (window,
  direction, counts vs the user's claim). Unambiguous single-prediction windows
  auto-attach with a provenance note; ambiguous links are proposed by Bonsai
  and HELD for ONE owner confirmation per prediction - never per-trade retyping.
- Auto-segment (verified BUILD_LOG 29, v2 in 30): absent trade_ids = auto-assigned by
  segment_predictions over [lock, min(next lock, outcome_at, lock+15min expiry));
  minute-precision locks get -60s tolerance with boundary flags. LINKED is capped
  at max_trades (default 3, per-prediction override; explicit lists exempt and
  always win). Overflow trades (post-expiry or over-cap, inside the full window)
  are NOT linked: they stay in trades_render.md and the block prints
  "+N more in window - see trades_render.md (session total M trades)".
  Expiry is by ENTRY time from lock_start - exits may overrun. Every user update
  stamps outcome_at on the open prediction, clamping its window.
- Fragment loader (verified BUILD_LOG 33): `load_predictions` stage (after parse)
  parses scribe MD fragments (`### Prediction #N — HH:MM UTC (window)` blocks,
  labeled lines, optional pred-meta footer) into the dict schema above, in memory
  (S7: no JSON in the real chain; --predictions JSON is test scaffolding only).
  Missing file/field or bad footer -> held dict {fingerprint, reason}, never crash.
  Fragments-run render is byte-identical to the JSON-path run on 11-26.
- Template v2 (owner stamp 2026-12-11, erratum): heading drops the window paren
  (`### Prediction #N — HH:MM UTC`); bold label lines `**Time:** HH:MM UTC |
  **Window:** <w>`, `**Status:**`, `**Prediction** (≤15 words): "<text>"`,
  `**Entry rationale:**`, `**Key levels:**`, `**Scenario analysis:**` (alias of
  Scenario), `**Risk plan:**`, `**Rules checked:**`, `**Outcome:**`. Status note
  may follow `—` or `→`. Window (owner 2026-12-12 erratum, BUILD_LOG 36): rendered
     section-first — script section from the lock clock (phase sections 07–09 /
     09–10 / 10–11 / 11–12 / 12–13 / 13:00–14:30, via `window_for_lock` at wrap time)
     determines where a trade happened; the source window label follows in parens when
     present and different (`7-9am (London Open)`), whatever the source designation
     (London/France/EU/...). Locks outside 07:00–14:30 clamp to the nearest section
     (pre-7am -> `7-9am`, post-14:30 -> `1-2:30pm`, BUILD_LOG 37) so EVERY Window
     line leads with a section; a label equal to the
     section or `N/A` is not repeated. Entry-rationale must NOT carry levels (Key levels field only;
  instruction, not script-stripped). **Source: REMOVED** from reports (future
  desired feature: "tools considered" list once tools are mapped).
- Unified template/status (owner 2026-12-12, BUILD_LOG 38): one block form — a
  **Prediction:** line makes a block claim-bearing (scored claim statuses ⏳ PENDING /
  ✅ CONFIRMED / ⚠️ PARTIAL / ❌ WRONG; evidence linkage cap-3/15-min in segment).
  🕕 blocks carrying a Prediction + claim/no status PROMOTE to predictions in the
  loader (rationale=user_read fallback, scenario=interpretation fallback, end_time
  dropped). Observation statuses 🕕 OBSERVATION (default) / ⏸️ NO ACTION /
  🌙 POST-SESSION / ⚪ FILLS ONLY are unscored sector blocks. Status/claim mismatches
  HELD in loader; legacy ⏸️ OBSERVING + bare PENDING normalize to ⏳ PENDING.
  Observation blocks render **Status:**/**Outcome:** when present. Per-script
  editing rules + responsibility matrix: `EDITING_RULES/INDEX.md`.
- Observations (owner defaults stamped 2026-12-11; deeper design later):
  `### 🕕 HH:MM[–HH:MM] UTC — Observation logged (NO prediction committed)`;
  fields `**Time:**` (range + optional `(N trades)`), `**Window:**` (fallback as
  above), `**User's read:**`, `**Locked read:**`, `**Interpretation:**`; no Source.
  Attachment follows the 15-min segmentation: trades by entry in [start, end]
  (end minute inclusive; single-time obs -> [t, t+15min)); `(N trades)` count
  mismatch -> HELD. No cap-3 (feedback is retrospective over trades taken).
  Rendered interleaved chronologically in Predictions with script Facts line;
  no status/outcome scoring. OBV/MFI measurement: PENDING (inline vs separate
  file undecided by owner). Outcome auto-score semantics: still undefined
  (PENDING lifecycle, deferred).
- Format v1.1 (lock_start in SECONDS script-stamped, outcome_at stamp,
  planned_direction token, pred-meta footer) is PROPOSED, awaiting owner
  stamp; segment already accepts outcome_at/planned_direction optionally.
  End timestamps are never manual fields - derived end = max assigned exit.

## RPT-5 Live fragment specs (SPEC, enforced at Steps 7/8 - TEMPLATES.md owner)
- Observation: Window (fallback to section windows 07-09/09-10/... when unsure),
  Lock (single time or range + "(n trades)" + trade-ids), Source, User's read
  verbatim, Locked read, Interpretation. Window/Lock/Source EMPTY = HELD.
- Prediction scaffold: status icon+word, <=15 words, scenario A/B/C labels;
  entry-rationale support levels are NOT templated data (removed, inaccurate).

## RPT-6 Homes (owner-corrected 2026-12-11)
- miniend/trading_sessions/ = blueprint at root (session_template.md, prep/)
  + simulated/live session instances in <date>/ subfolders (auto .role on create).
- Snapshots + TEST perf.db stay in processed/reconciliation/<date>_tracer/
  (experiment evidence, never canonical). Live DB writes only via tested commit
  stage on a TEST copy until owner stamp.

## RPT-7 Roles (hard rule #213 + LOOP)
- Main model: passes user words verbatim via scribe --raw, deduces/judges only.
- Bonsai: fills creative slots, proposes links/verdicts (background, $0 GPU).
- Scripts: stamp, validate, compute, HELD, render - all mechanics and numbers.
- Owner: stamps breaking format changes, Step-9 freeze, link confirmations.
- opencode free workers build leaves ($0); Hermes verifies independently.

## Rule index (add per leaf; each entry: rule -> enforcing contract/test)
- RPT-3 -> stages/render.py contract + tests/test_render_trades_stage.py (27)
- RPT-4 -> stages/wrap_predictions.py contract + tests/test_wrap_predictions_stage.py (28)
- RPT-5 -> TEMPLATES.md live block specs (spec until Steps 7/8 enforce it)
