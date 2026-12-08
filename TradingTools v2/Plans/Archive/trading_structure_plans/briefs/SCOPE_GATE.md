# SCOPE GATE — read before every round

The user's `TradingTools v2/Instruction_short_term.md` defines the work. It names FOUR in-scope folders
and a "look for scattered files" sweep. It does NOT authorise reading other sections' code.

## IN SCOPE (the only things a brief may read)
1. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow` (incl. `Feedback/`, `Old TradingSessons/`,
   `Trading sessons/` + its `findings/` and `query-ai-scripts/`)
2. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_24`
3. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25`
4. `E:/1TradingApp/TradingTools/docs` (incl. `templates/`)
5. The skills index `TradingTools v2/TRADING_SESSION_SKILLS.md`

## EXPLICITLY OUT OF SCOPE
- **All other scripts under `TradingTools/miniend/scripts/`** — `07-09am_open/`, `_shared/`,
  `queries/`, `report_parts*`, `cdp_*`, `check_*`, `c1..c11_*`, `build_*_payload.py`.
  These are report generators and app plumbing. They are NOT trading material.
- `architecture/`, `.hermes/skills/` (except what the skills round reads), `.opencode/`, `.dsh/`,
  `node_modules`, `.venv`, `NinjaTrader Data/`, `TradingTools/src/`, `TradingTools/etl/` (code).
- Any script whose job is generating, rendering, importing or transforming data.

## SWEEP RULE (filename-only)
Scattered trading CONTENT (reports, trade records, feedback, rulebooks) found outside the four
folders may be **reported by path and size**, never opened. Example already found:
`TradingTools/etl/trades_report/{enriched,migrated,reviewed}_trades.json`.

## IF UNSURE
Do not open it. Write `OUT-OF-SCOPE-LISTED <path>` in the gaps section and move on.

## WHY THIS EXISTS
Round R03 (first attempt) mapped the report-generator pipeline
(`render_pre_london_report.py`, `payload_core.py`, `scan_07_09am.py`) because the brief said
"scripts". The user corrected it: those are report generators, not trading material, and were never
named in the instruction. A brief that wanders into other sections' code produces a document the
user cannot use and cannot trust.
