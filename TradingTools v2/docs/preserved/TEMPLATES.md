# S7 — TEMPLATES (origin map + one-format union; owner sign-off = issue #13)
## Rule: edit ORIGINS once. Generated instances are never hand-edited.

## Origins (edit here)
| ID | Origin file | Owns | Status |
|---|---|---|---|
| T1 | `miniend/scripts/scribe_v1/scribe_pro_prompt.md` (v2 copy: `miniend/scripts/scribe/` when G0 lands) | Live block templates: observation, prediction, trade row, lesson | Byte-stable today; changes: prediction ≤15 words, Window fallback to main sections, Lock range `07:07–07:13 (6 trades)`, multi-trade observation variant, Window/Lock/Source validated non-empty in code |
| T2 | `TradingTools/miniend/TradingWorkflow/trade-analysis.md` | Feedback MODEL: Session Logging Protocol, Analysis Levels 1–3, per-trade Analysis + Raccoon Feedback definitions | Foundation — redefine FIRST, propagate to T3 |
| T3 | `template_NQ_EU_session.md` — v1 original in `testing_trading-11_25/`; preserved v2 copies at `data/raw/sessions-11_26/` + `scripts/pipeline/testing_trading-11_26/` (absent from v1 11_26 folder today — corrected 2026-12-10). Ancestor `template_11_25_session.md` (copied into 11_26 folder 2026-12-07, HANDOFF:61) is REFERENCE/history only; `template_NQ_EU_patterns.md` is a pattern catalogue → `rules/analysis/`, not a template |
| GEN | `TradingTools v2/miniend/trading_sessions/session_template.md` (S5-G4 output) | **Generated** canonical 8-section template (S1 tree node). NEVER hand-edit; regenerated from T1–T3 + S2 skeleton | Generated artifact — erratum in S5_FINAL §4 (2026-12-10) |

## The one format = union inside S2/S5's frozen 8-section frame (nothing lost)
| Generation | Contributes | Source files |
|---|---|---|
| Feedback era | Per-trade Analysis questions · What-Actually-Happened measurements (24 deduped, ~15 scriptable) · verdicts | `TradingWorkflow/Feedback/*` (9) |
| Index era | 21-col trade row (ticks/P&L/MAE/MFE/ETD/potential_2min/exit_quality/grade/rules/notes) · manual-field preservation · EU/MID/US suffix | `Trading sessons/`, `Trading_Index.md` |
| MID template | Pre-commit discipline: Risk plan · Scenario Trigger/Action table · Rules checked · PARTIAL+2h look-ahead · capture rate · Rules-to-drill · measurement tracker | FORMAT_FILTER six IMPORTs |
| 11-26 canonical | Pre-Session keepers (overnight range, startup price, VWAP@open, key levels, stored sentiment — NOT Regime/Round numbers/Bars verified) · Phase Schedule (section events ≤14:30) · Prediction/Observation blocks · Session Summary | testing_trading-11_26 |
| Frozen frame | S2 8-section skeleton, loss-first render; S3 32-rule namespace | S2_FINAL §3, S3_FINAL |

Field-level union table (every field × generation → slot) is the sign-off
artifact: draft it generation-by-generation, owner ticks each row. Sign-off
unblocks Production P2.3 + P3.1 (issue #13) and freezes PROPOSAL §4's
provisional DB columns (predictions/observations/lessons/unclassified_blocks).

## Live block specs (T1, the two session templates)
**Prediction:** `### Prediction #N — HH:MM UTC (window)` · Status icon+word
(⏸️ OBSERVING / ✅ CONFIRMED / ⚠️ PARTIAL / ❌ WRONG) · Prediction ≤15 words ·
Risk plan (trigger/stop/target/max-loss/cutoff) · Scenario table A/B/C ·
Rules checked ✅⚠️❌ · Outcome + 2h look-ahead. No support-level filler.
**Observation:** `### 🕕 HH:MM UTC — Observation logged` · Window (fallback:
main sections 7–9/9–10am…) · Lock (single time or range+(n trades) +
trade-ids) · Source · User's read (verbatim) · Locked read (script-verified,
`[subjective-unproven]` for judgement) · Interpretation. Empty fields fail
validation in the brief builder — placeholders like 11-26's `N/A` blocks are
rejected to `unclassified_blocks`, never filed as observations.
**Trade fragment:** script-written 21-col row(s) — Bonsai never formats trades.
**Lesson fragment:** rule IDs + text + kind (learned / improved-on / drill-next).

## Category spectrum (where a note belongs — established 2026-12-10)
Every filed block sits at exactly one rung; promotion between rungs is a
deliberate act with a gate, never automatic:
`observation` (locked facts + trader's read at the time) → `feedback`
(end-of-session evaluation: did-right / improve / raccoon verdict) →
`lesson_candidate` (idea/hypothesis — OPEN, in the measurement tracker with a
tally, e.g. "leg up→down 3×, needs another date") → `lesson` (graduated:
repeated across dates or measurement-confirmed; kinds learned/improved-on/
drill-next) → `rule` (rules section only, moves LAST under revision).
`structural proposal` (template/format change ideas) is a side channel into
TEMPLATES.md, never into lessons. **pattern_0915_0922.note.md ruling:** primary
= observation (decision chain, verbatim quote); its pattern sentence =
lesson_candidate OPEN linked from that observation. NOT a lesson, NOT a rule,
NOT feedback — it becomes a lesson only when another date repeats the pattern
and the tracker graduates it.

## Divergences the union must resolve (11-26 measured)
P&L cell formats (4 styles) → one canonical money format from `clean_money`;
duplicate Prediction #1/#2 06:55 headings → numbering by Lock time, enforced
by builder; `POST-SESSION` duplicate observations → dedupe by (lock,start,
text-hash); carried-forward rules → DB + Lessons, not day-to-day text.

## Starting session template (established 2026-12-10 — S7-G2 build spec)
The first fragment of every session (`kind=presession`), script-filled from the
query library, rendered at the top of the day file. Fields (all UTC):
- **Header:** date, instrument, market window (e.g. EU 07:00–11:30), isolation
  line ("rules/doctrines inherited, NO records copied"), session intent slot
  (user/Hermes: trading vs data-gathering experiment — cf. 11-26 lesson).
- **Overnight range** H–L + ticks + midpoint (`query_overnight_hl`)
- **Price at startup** (latest locked bar + its time) + ticks from midpoint
- **VWAP at open** (`query_vwap_at`) · **Yesterday H/L** (`query_yesterday_hl`)
- **Last 30-min range** (FORMAT_FILTER import) — updated by `--raw` reads, not startup
- **Key levels:** swing/prior-day only, NO round numbers — *definition still
  OPEN (owner decision pending; until then: prior-day H/L + overnight extremes)*
- **Sentiment (stored):** divergence + components from `news_sentiment.duckdb`
  (read-only lookup; daily refresh is an upstream dependency, not S7's job)
- **📅 Phase Schedule:** section events (major/custom only, ≤14:30 UTC) from
  `scripts/sections/*/event_data` with window+doctrine — extractor in query lib
- **Explicitly EXCLUDED:** Regime/ADX line, Round numbers, Bars-verified count
  (11-26 had all three; owner ruling drops them), NT chart read (vision/manual
  note slot if wanted, never script-faked), carried-forward rule TEXT
  (rules go to DB Lessons; starting template shows at most a pointer count)
Scripts: `session_startup.py` (contents replaced; calls query LIB functions,
returns dict → orchestrator writes fragment) + new `start_session` orchestrator
stage (creates `raw/incoming/<date>/`, `processed/journal/<date>/`, writes the
presession fragment, prints NOTHING human-table-shaped).
Acceptance: regenerate 11-26 Pre-Session+Phase Schedule from bars/events and
diff values vs report lines 11–32 (overnight 25,027.00–26,170.25, VWAP 26,403.31).

## Generator map (measured 2026-12-10 — what produces what, and the replacement)
| Artifact | Generator today | Replacement in v2 |
|---|---|---|
| `template_NQ_EU_session.md` (T3), `template_11_25_session.md`, `template_NQ_EU_patterns.md` | **None — hand-authored markdown origins.** Zero `.py` references anywhere in TradingTools (grep). Copied by hand 11-25→11-26. `template_11_25_session.md` even instructs *"Copy this skeleton into `2026-11-25_NQ_EU.md` and fill as the session runs"* — manual copy is the generation mechanism. Patterns tail admits its analysis script is `TODO` (`/scripts/pre-london-pattern-scan.py`, never built); entries were hand-added under its field schema | No script to replace: the G2 **template-builder stage** instantiates T3's skeleton; origins stay hand-edited md. Patterns catalogue is reference content, entries become findings. **Lineage verdict (2026-12-10): 11-26's single-day-file structure descends from T3 + session_startup output + scribe blocks — NOT from template_11_25's separate 4-doc model (no trade_analysis/signs_missed/lessons files were ever produced for 11-25/11-26). Foundation = T3 skeleton + startup dict + scribe blocks; template_11_25 contributes only its prediction/outcome field ideas to the union** |
| Pre-Session block + Phase Schedule in session docs | `query-ai-scripts/session_startup.py`: `query_market_data()` dict → `write_daily_checks_markdown()` writes `<date>.md` into Trading sessons/. Phase Schedule lines are HARDCODED in that template string (:199-205) — explains 11-26's overlapping windows | Same script, contents replaced (register #7): keep overnight/VWAP/startup queries; DELETE ADX/regime (:104-144) and round-number S/R (:146-154 — source of 26,300/26,500); Phase Schedule from `event_data` extractor; sink = presession fragment via orchestrator, not daily-checks file |
| `pattern_0915_0922.note.md` | Hand-written scribe `--inbox` note (frontmatter kind/mode), filed by Bonsai | Same mechanism (scribe --inbox), Tier-0 raw input — no generator needed |
| Live prediction/observation blocks | `scribe_pro.py` + `scribe_pro_prompt.md` (T1) | Same scripts, split at G3 behind unchanged CLI |
| Event measurements (findings) | `Trading sessons/measure_0900_event.py` (101L), `measure_event_bars.py` (170L) — v2 copies exist at `scripts/live/event-classifier/` | REVIEW verdict at G0: candidates to feed Phase Schedule/findings; strip-to-functions like everything else |
**Status of the \"starting session template\" today:** SPEC (this section) +
hand-filled prototype MD in v2 reports/ — **no v2 script generates it yet**;
build is G2. Its foundation scripts ARE from the Trading sessons area
(session_startup + _raccoon_query), now registered with keep/strip per function.

## Foundation map — session_startup.py (adopted ancestor of the start template, 2026-12-10)
Live v1: `Trading sessons/query-ai-scripts/session_startup.py` (277L, raccoon-coach
startup step 3). v2 copy differs by +1 Round-numbers line (drift, register #7).
**Adoption rule:** its data dict + markdown sections are the skeleton the new
`start_session` stage must reproduce (keepers) — deviations only via this map.

| Piece (lines) | Today | Verdict for new start template |
|---|---|---|
| `parse_args` (:26) | `--date/--instrument/--replay-db/--daily-checks-dir`, hardcoded PROJECT_ROOT | REPLACE args: date+instrument only; paths from `_paths.py`; sink arg deleted (orchestrator owns folders) |
| `normalize_date` (:35) / `get_previous_session_date` (:42) | YYYYMMDD→ISO; −1 day skipping weekends | KEEP (holiday-blindness noted, same as today) |
| `query_market_data` §1 overnight (:59-75) | prev-day MAX/MIN bars_1min → high/low/range/midpoint dict | KEEP as query-lib fn `overnight_hl()` |
| §3 first bar (:81-100) | open time, price_at_open (first close), vwap_at_open, volume, ticks_from_midpoint | KEEP as `startup_price()`+`vwap_at()` (merge with _raccoon_query fns at dissection — pick canonical by value diff, R2-style) |
| §4-5 ADX/regime (:104-144) | simplified DX from 14 closes → Trending/Ranging | **DELETE** (owner ruling; report field dropped — DB cols question is R4) |
| §6 round S/R (:146-154) | nearest ±100/200 round numbers | **DELETE** (banned recipe; source of 26,300/26,500) |
| Yesterday H/L in Key Levels | = prev-session = overnight values aliased (:78-79) | KEEP but honest: separate `query_yesterday_hl` when dissection lands; until then label = overnight |
| `write_daily_checks_markdown` (:162-220) | `<date>.md`: Pre-Session (overnight/current/VWAP/S-R/Regime) + Key Levels + hardcoded Phase Schedule (:199-205) + Post-Session blanks | REPLACE sink+sections: emit presession FRAGMENT (keepers only, TEMPLATES spec above); Phase Schedule from event_data extractor (R6); Post-Session blanks die (end-prep owns post-session now) |
| `print_dashboard` (:221) + `main` (:256) | human dashboard print + writes file | STRIP print (orchestrator logs one line); main becomes `start_session` stage CLI `--date [--dry-run]` |
| Sentiment | NOT queried by startup (11-26 values manual) | ADD lookup (R5 schema first) — only new data source in the new template |

**Living-plan rule (adopted 2026-12-10):** every script entering the register
gets this same per-function map BEFORE stripping; BUILD_LOG records how each
strip propagates to dependents (template fields, CLI contracts, DB cols).
When all foundations are mapped, the G2 build is assembly, not archaeology.
