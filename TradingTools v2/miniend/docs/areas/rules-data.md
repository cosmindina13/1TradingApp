# rules (data) — miniend area doc
Status: DRAFT (2026-12-12, BUILD_LOG 44) · Area path: `TradingTools v2/miniend/rules/` · Template: Purpose · Contents · Inputs · Outputs · Scripts · Rules · Verify (same in every area)

## Purpose
Rule TEXTS that live with the sessions that use them (S2 grain) — trading/analysis rule content, as opposed to docs/rules/ which DOCUMENTS rules. Currently empty shells awaiting the rules re-organisation.

## Contents
| Path | What it holds |
|---|---|
| `analysis/` | analysis rule texts (currently empty) |
| `reports/` | report rule texts (currently empty) |

## Inputs
- rule texts authored during rules re-org (future)

## Outputs
- (future) sessions/reference read these at review time

## Scripts responsible
- - none wired yet (wrap passes Rules checked prose through; no script reads this folder)

## Rules
- - This folder is DATA, not documentation — docs about it live in docs/rules/
- - Populating producers/templates is rules re-org scope (BUILD_LOG 39 D3/D5)

## Verify
`find rules -type f` — empty until re-org lands content.
