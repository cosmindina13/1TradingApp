# rules/ catalogue v1 — 3 categories, faceted (not tree-sorted)

Status: ORGANISATION PROPOSAL v1, 2026-12-13. Sources: the 8 gathered files in this
folder (`INDEX.md` lists them). Machine version: `CATALOGUE-3cat-v1.csv` (58 rows:
35 `R-*` + 10 `OBV-MFI-*` + 13 unnumbered doctrines `U*`). Nothing reworded in source
files; this is an index layer over them. Old IDs stay — facet codes replace the
ad-hoc hashtag index in `rulebook-index-v1.md`.

## Why the old sorting fails

Old sections (LIQ / ENTRY / MGMT / MISTAKE / SESSION) sort by *where a rule was
written*, so one lesson repeats under 4 IDs. Measured repeats across the 8 files
(case-insensitive mention counts, scripted):

| repeated lesson | mentions | files |
|---|---|---|
| MAE/MFE diagnostic | 189 | 5 |
| bar-close / confirmation wait | 132 | 5 |
| structural/session window | 136 | 7 |
| flat/wait in chop, no-edge | 124 | 7 |
| exhaustion vs continuation | 108 | 6 |
| counter-trend / fighting tape | 67 | 8 |
| OBV+MFI+P agreement language | 59 | 8 |
| revenge / need-to-recover | 23 | 4 |
| first stop = accept flip | 9 | 3 |
| MFI extreme = condition, not trigger | 8 | 2 |

A *tree* would force each repeat into one box and lose the others. A **facet cube**
keeps it: every rule = one cell `A × B × C`. A new event is qualified by filling
A, B, C with measured values, then matching cells.

## The 3 categories (common factors)

### A — TERRAIN · "Where am I standing?" (market state, observable before intent)
| facet | values (all measurable) |
|---|---|
| A1 window | UTC clock vs named events (07 pre-London, 08 London, 09 Euro, 09:19/09:50, 12:00, 12:30, 13:30), digestion (post-event), transition (≤60m pre-event), dead zone between report anchors, late session |
| A2 regime/tempo | trend↑ / trend↓ / range / chop-zigzag / transition / digestion — from last 5 bars: same-dir count + range ticks (TEMP-02: chop <30t avg alternating, trend >30t 3+) |
| A3 location | vs support/resistance wall, key level (ONH/L, YH/L, VWAP side, round-100 on demand), range edge/mid/top/bottom, session extreme; distance in ticks |
| A4 legs | HH/HL vs LH/LL staircase, 3+ consecutive same-direction closes, range expansion/compression |

### B — TAPE · "What is flow proving right now?" (evidence & confirmation stage)
| facet | values |
|---|---|
| B1 agreement | sign of each of Price / OBV / MFI / Delta on 1m AND 15s: all-agree vs diverge (absorption: P↑Δ−; distribution: P↓Δ+). Code it: `P↑ O↓ M↑ Δ−` |
| B2 vol-conviction | Price dir × volume (U1 table): ↓+HI conviction / ↓+LO exhaustion / ↑+HI real / ↑+LO weak; vol vs 10-bar avg (climax >2×) |
| B3 exhaustion-state | MFI <30 / >70 = *condition*, climax print at extreme, dying momentum, leading tells (MFI↑ OBV→ P→ = loading, U5) |
| B4 confirmation stage | mid-bar / closed / 1-bar reaction / 2+ follow-through bars / stabilization 1–3 bars post-capitulation / 3rd contested candle / chase distance (ticks already moved) |

### C — TRADER · "What am I doing to myself?" (intent, position, self, risk shape)
| facet | values |
|---|---|
| C1 intent | follow / fade / scalp / wait-flat / **experiment (pre-tagged, U12)** |
| C2 position state | flat / in-trade (MAE, MFE, duration) / after Target1 / stops-same-direction count: 0, 1, 2, 3 |
| C3 self-state | patient / hope (no B4) / need-to-recover / revenge / tilt / end-of-session tired |
| C4 risk shape | stop at swing? ticks vs section bar range / target set pre-entry? from impulse-structure / size (hope = ≤50%) / bracket vs manual close |

**Master rule, in cube language:** enter only when A (terrain) + B (tape agrees)
+ C (clean self, sized risk) all pass. Any leg failing = wait, flat, or half-size
per the matched rule. Flat is a position when A/B say no-edge (`U3`).

## Repeat clusters — same cell, many costumes (the catalogue payoff)

1. **FLIP-REFUSAL** — `A2 trend flipped + A4 LH/LL + B1 evidence flipped + C2 ≥1 stop + C3 need-recover`
   = ENTRY-02, MISTAKE-01, MGMT-08, TEMP-01, TEMP-03, U2; instances: 11-24 cluster B,
   11-25 #12/#13, 11-26 #3 (MAE $560 / MFE $15). *One cell; count instances, don't re-learn.*
2. **NO-CONFIRM ENTRY** — `B4 mid-bar/no close + C3 hope` = ENTRY-01, ENTRY-03, MGMT-06;
   instances: 11-25 #183 pattern, 11-26 trade 2 (12s early — paid, still violation).
3. **CHOP = FLAT** — `A2 chop + A1 dead/digestion window + B1 no agreement` = SESSION-01/03,
   LIQ-06, TEMP-02, OBV-09, U3; `C1=wait`.
4. **EXTREME ≠ TRIGGER** — `B3 MFI<30 or >70 / climax print alone` = OBV-04/06/08, ENTRY-06, U1.
   Needs B1+B4 before acting. Mirror pair: OBV-06 (low) ↔ OBV-08 (high, bullish day).
5. **BUYING HIGHS** — `A3 range-top/resistance + B4 no confirm + C1 breakout-chase`
   = ENTRY-05/07, LIQ-01–05; instances: legacy 07-28/07-29 "buying highs in ranging markets".
6. **EXIT LEAVES MONEY** — `C2 in-trade + C4 no pre-set target` = MGMT-02/05, U11;
   instances: 11-26 ×3 (80%+ MFE uncaptured).
7. **TILT LOOP** — `C3 revenge/hope/tilt + C2 consecutive losses` = MISTAKE-02/04, MGMT-06, U2.
8. **EVENT BREAKS RANGE** — `A1 named event + A2 regime change` = LIQ-07, SESSION-02, ENTRY-10, MGMT-09.

## Qualify a NEW event/scenario (the worksheet)

Fill from data, not vibes — every cell has a source already named in the rulebook:

```
A1 window:      ____ UTC        named event? Y/N  dist-to-next-event ____m
A2 tempo:       last5 bars: same-dir __/5, avg range __t  -> trend/range/chop/transition
A3 location:    nearest level ____ (dist __t) | VWAP side +/- __t | range pos __% (0=top,100=bottom inverted: state it)
A4 legs:        HH/HL or LH/LL staircase? 3+ same-dir closes? Y/N
B1 agreement:   1m: P_ O_ M_ Δ_    15s: P_ O_ M_ Δ_    -> agree / diverge(type)
B2 volume:      last bar vol __ vs 10-avg __  (x__)   Pdir x vol = U1 cell ____
B3 state:       MFI __ (extreme? condition only)  climax print? loading tell?
B4 stage:       mid-bar / closed / follow-through bars __ / already moved __t (chase?)
C1 intent:      follow / fade / scalp / wait / EXPERIMENT(pre-tagged)
C2 position:    flat/in-trade MAE__ MFE__ / Target1 hit? / same-dir stops __
C3 self:        patience or hope/revenge/need-recover? (honest tick)
C4 risk:        stop __t at swing? section-bar __t / target set pre-entry from ____?
```
Match: a rule fires when **all its trigger facets** (CSV column 3) equal/compatible
with the worksheet (`*`/unspecified = any). Rank matches by #facets specified
(most specific first). Worked matches:

- **11-25 #12/#13** — B1 `MFI↑45→61, OBV flat→up, P flat→up` = U5 loading; C2 stops=1 after #12.
  Fires: U5 (don't short into load), U2 (accept flip). Verdict: no short #13. ✔ was the loss.
- **11-26 08:45 short** — A2 trend↑ bullish day, B3 MFI 75.9 alone, B1 no rejection/OBV-down.
  Fires: OBV-08. Verdict: condition ≠ trigger. ✔ −$585 as recorded.
- **11-24 cluster B** — A1 dead zone, A4 LH/LL staircase, B1 `OBV bleed, MFI 60→30`,
  B2 ↓+HI conviction (U1), C2 stops 1→3, C3 need-recover.
  Fires: U1, U2, U3, cluster-1. Verdict: flat, then accept flip down. ✔ −$1,800 cluster.

No match = genuinely new cell → log as `TESTING` example under a U-id; promote at
3 clean examples (OBV rule) / 2 sessions (TEMP rule) — unify that bar when adopting.

## Future rule card (replaces loose hashtags)

```
ID: <keep R-*/OBV-* numbering, or U<n>>
A: A1=.. A2=.. A3=.. A4=..      B: B1=.. B2=.. B3=.. B4=..
C: C1=.. C2=.. C3=.. C4=..
ACTION: <one line, imperative>
STATUS: DOCTRINE | TESTING | OPEN | CANDIDATE      EXAMPLES: <date/time/values>
```
Add the row to `CATALOGUE-3cat-v1.csv` same commit. Phones: the scenario cheat-sheet
in `rulebook-index-v1.md` becomes 3 questions (A? B? C?) instead of 4 step-lists.

## Open items this catalogue does NOT decide
- Promotion bar differs (OBV: 3 examples; TEMP: 2 sessions) — pick one.
- R-MISTAKE-04 says ">20:30 ET" while the project uses UTC-literal times — needs an
  owner ruling before A1 coding (flagged, not silently converted).
- U9 (3rd contested candle), U14 (leg alternation), U15 (09:30 asymmetry) stay OPEN — cells exist, actions unproven.
- Round-number levels: on-demand only (LIQ-05 note, 2026-12-10) — kept as A3 optional.
