# Trading Rule Book — Index (generated)

> **GENERATED — do not hand-edit.** Produced by `scripts/core/gen_rule_index.py`
> from the `###` headings of `miniend/rules/rulebook-v1.md`: one row per record,
> one row per heading minus tombstones. Re-run the generator after any rulebook change.

| ID | Title | Lifecycle / Status | Card action (one-liner) |
|----|-------|--------------------|-------------------------|
| R-LIQ-01 | Support Zones | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Wait for price to test support and bounce (1-min bar close in your favor) before entering. |
| R-LIQ-02 | Resistance Zones | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Wait for price to test resistance and get rejected (1-min bar close against you) before entering in the opposite direction. |
| R-LIQ-03 | Liquidity Walls | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Identify major liquidity walls before entering. |
| R-LIQ-04 | Market Regime | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | In trending regimes, only take trades in the direction of the trend. |
| R-LIQ-05 | Key Levels | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Before entering, check all key levels. |
| R-ENTRY-01 | Bar Close Rule | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Always wait for the 1-min bar to close before entering a counter-trend setup. |
| R-ENTRY-02 | Trend Alignment | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Before entering, identify the trend using 1-min bars. |
| R-ENTRY-03 | One-Bar Rule | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Count the bars. |
| R-ENTRY-04 | Entry vs VWAP | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Before entering, check price vs VWAP. |
| R-ENTRY-05 | Entry vs Recent Range | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Wait for entries near swing points. |
| R-MGMT-01 | MAE/MFE Ratio | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | If MAE >> MFE, stop taking trades in that direction. |
| R-MGMT-02 | Scale-Out Quality | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Set bracket orders (stop + target) and let them work. |
| R-MGMT-03 | Duration vs P&L | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Match your hold time to your setup. |
| R-MGMT-04 | Stop Placement | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Place stops below swing lows (longs) or above swing highs (shorts). |
| R-MGMT-05 | Target Logic | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Set Target1 at 10-15 ticks. |
| R-MISTAKE-01 | Counter-Trend Entry | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Check trend alignment (R-ENTRY-02) before every entry. |
| R-MISTAKE-02 | Revenge Trading | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | After every loss, take a 60-second keyboard break. |
| R-MISTAKE-03 | Manual Close Bleed | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Set bracket orders (stop + target) and let them work. |
| R-MISTAKE-04 | End-of-Session Tilt | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | After 20:30 ET, if session P&L is positive, close the platform. |
| R-LIQ-06 | Pre-London Session Behavior | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | In pre-London (07:00-08:00 UTC), trade range-bound: fade resistance, buy support. |
| R-LIQ-07 | London Open Regime Change | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | At 08:00, RESET your bias. |
| R-ENTRY-06 | Exhaustion Print Recognition | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | If you're in a drawdown and an exhaustion print occurs at your stop level — that's the signal to ADD or hold, not stop out. |
| R-ENTRY-07 | Range Top/Bottom Discipline | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | At range top: ONLY short with confirmation (bar close down + negative delta). |
| R-ENTRY-08 | Delta-Price Divergence Recognition | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | When price moves opposite to delta at key level: **WAIT.** Do not enter in direction of price move. |
| R-ENTRY-09 | Fake Reversal Detection | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | On a single counter-trend bar: **WAIT.** Do not enter. |
| R-MGMT-06 | Position Sizing for "Hope" Trades | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Before every entry, ask: "Is this a hope trade?" If yes (no confirmation, event-driven, range extreme), cut size to 50% or skip. |
| R-MGMT-08 | Counter-Trend MAE>MFE Survival | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | If MAE exceeds MFE on a counter-trend entry, exit on the first structural break (prior swing low/high with volume). |
| R-SESSION-01 | Digestion Zone Avoidance | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | When volume drops >40% from event peak AND range compresses >50% AND CVD flat (±50) → NO NEW ENTRIES. |
| R-SESSION-02 | Structural Event Windows | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | Specific UTC times act as structural volume events that break digestion zones and establish directional trends. |
| R-SESSION-03 | Transition Period Discipline | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | The period immediately before a structural event (e.g., 11:30-12:00 UTC before 12:00 event) is a "transition period" — volume may tick up slightly, range may expand slightly, but CVD remains flat and no directional conviction exists. |
| R-ENTRY-10 | Post-Capitulation Stabilization Entry | UNKNOWN (backfilled — no lifecycle state recorded in the source) / ACTIVE | After a capitulation: (1) WAIT — do not enter on the capitulation bar. |

## Retired (tombstoned — not rules, no row in the table above)

| Retired ID | Disposition | Redirect / note |
|------------|-------------|-----------------|
| R-DIR-01 | NEVER-MINTED+tombstone | - |
| R-EXIT-01 | TOMBSTONED | - |
| R-MGMT-07 | RETIRED+tombstone | - |
| R-TEMP-01 | DEAD | - |
| R-TEMP-02 | DEAD | - |
| R-TEMP-03 | DEAD | - |

## Index set derivation

- heading set: every `###` heading in `rulebook-v1.md` that carries an `R-` id
- index row set: the headings, minus tombstones
- a tombstoned id is listed in the retired table above and has **no** row in the rule table
- the observation heading (`### 📝 R-MGMT-09`) is not a penalizable rule and has no rule row
