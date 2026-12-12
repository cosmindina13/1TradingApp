# trading_sessions — miniend area doc
Status: CURRENT (2026-12-12, BUILD_LOG 44) · Area path: `TradingTools v2/miniend/trading_sessions/` · Template: Purpose · Contents · Inputs · Outputs · Scripts · Rules · Verify (same in every area)

## Purpose
Session documents in human-readable form: the frozen 8-section template, per-date working renders, per-section docs, and the ONE flattened archive day doc per session.

## Contents
| Path | What it holds |
|---|---|
| `session_template.md` | FROZEN 8-section day template (gate P3.3): Header · Active Lessons · Measured Facts · Predictions · Trades · Trade Review · Signs Missed · Lessons (+ arithmetic check) |
| `prep/` | session preparation/blueprint area |
| `<date>/trades_render.md` | working render: all trades table + Total (render stage) |
| `<date>/predictions_render.md` | working render: interleaved blocks with linked trades + Facts (wrap stage) |
| `<date>/sections/<date>_EU_<section>.md` | per-section combined docs (assemble stage) — working set |
| `<date>/archive/<date>_NQ_day.md` | THE archive file: flattened one-file session (assemble day doc) — exactly one file per session in archive/ |

## Inputs
- ctx.rendered channels from wrap/render/assemble stages (via orchestrator sinks)
- prep material for future sessions

## Outputs
Session docs a human opens: working renders at `<date>/`, section docs in `sections/`, flattened archive doc in `archive/`.

## Scripts responsible
- - [render](../rules/editing/render.md) (trades table)
- - [wrap_predictions](../rules/editing/wrap_predictions.md) (blocks + Facts + Window rule)
- - [assemble](../rules/editing/assemble.md) (sections/ + archive day doc)
- - [upload_reports](../rules/editing/upload_reports.md) (writes all sinks)

## Rules
- - Template sections with no producer yet (Measured Facts, Active Lessons, Trade Review, Signs Missed, Lessons) print HELD pointers — never invented content
- - Archive day doc tokens (POST-SESSION) render last; section nets must sum to the day net (script arithmetic)
- - DB upload of the same session: see operations/upload-session.md (archive doc and DB rows come from the same run)

## Verify
`ls <date>/archive` shows exactly one `<date>_NQ_day.md`; grep its Arithmetic line vs trades Total.
