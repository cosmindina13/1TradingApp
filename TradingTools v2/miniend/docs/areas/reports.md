# reports — miniend area doc
Status: DRAFT/LEGACY (2026-12-12, BUILD_LOG 44) · Area path: `TradingTools v2/miniend/reports/` · Template: Purpose · Contents · Inputs · Outputs · Scripts · Rules · Verify (same in every area)

## Purpose
Day-file prototypes from before the trading_sessions format froze. Kept visible (not deleted) until the rules re-organisation decides their archival.

## Contents
| Path | What it holds |
|---|---|
| `2026-11-26_NQ_EU_START_TEMPLATE_PROTOTYPE.md` | start-template prototype day file — the ancestor of the trading_sessions/<date>/ format |

## Inputs
- hand-built prototype content (2026-11-26 example)

## Outputs
Reference only — superseded by trading_sessions/ renders + archive day doc for the same date.

## Scripts responsible
- - none (no script writes here)

## Rules
- - Do not extend prototypes; new session docs belong in trading_sessions/
- - Move to docs/archive/ (as a doc) or raw/archive/ (as data) when the re-org decides — owner call

## Verify
`ls reports/` — expect only the prototype until re-org.
