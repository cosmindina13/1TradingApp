# 09–10am Feature Matrix

**Status:** Phase 1 classification  
**Scope:** Existing 09–10am scanners and shared global features

## Classification

| Class | Meaning |
|---|---|
| `GLOBAL_PRIMITIVE` | Neutral calculation with compatible units and anchors across windows |
| `GENERAL_EVENT_MEASUREMENT` | Reusable measurement when the event supplies its boundaries and policy |
| `EVENT_SPECIFIC` | Named event rule, threshold, or label |
| `TIMEFRAME_SPECIFIC` | Fixed UTC window or 09–10am context |
| `LEGACY_REPORT` | Existing output/field retained for compatibility |

## Global features available now

| Feature | Definition | Shared source | 09–10am use |
|---|---|---|---|
| 30-minute volume total/average | Sum/mean volume over the canonical 30-minute UTC window | `market_features_30m/1` | Default volume context for all scanners |
| Same-window volume baseline | Mean/median/range/stddev of complete historical sessions for the identical clock window | `market_regime_baselines_30m/1` | Context comparison, not event labeling |
| Prior-session feature query | Rows strictly before the evaluated session | `shared/query.py` | Causal baseline access |
| Net points | Last close minus first open | `shared/measurements.py` / event module | Segment/event measurement |
| Range points | Maximum high minus minimum low | `shared/measurements.py` | Resistance/flow/box evidence |
| Path points | Sum of bar high-low ranges | `shared/measurements.py` | Movement efficiency evidence |
| Efficiency | Absolute net divided by range | `shared/measurements.py` | Movement evidence only |
| Coverage | Expected/observed/missing/duplicate bars and status | `shared/coverage.py` | Every scanner result |
| UTC half-open window | Start inclusive, end exclusive | `shared/coverage.py` | New adapters and queries |
| Normalized result envelope | Common metadata, measurements, features, labels, comparisons, warnings | `miniend.result/1.0` | Repository output |

## General event measurements

| Measurement | Required inputs | Current users | Boundary |
|---|---|---|---|
| Direction | Signed movement, flat policy | Open, chop, phase | Formula global; threshold local |
| Segment duration | Start/end, bar count | Phase, event length, box | Global |
| Bar/body range | OHLC bars | Opening, 09:19, box | Global calculation |
| Opposing-bar selection | Reference direction, candidate bars, range metric | Opening resistance | General candidate; relation policy caller-owned |
| Aligned-bar selection | Reference direction, candidate bars, range metric | Opening flow | General candidate; relation policy caller-owned |
| Chop test | Segment net, absolute threshold | 09:15–10:00 | General candidate; threshold local |
| Magnitude bucket | Signed/magnitude value, caller thresholds | 09:19 drop | General candidate; thresholds local |
| Range-width bucket | Range points, caller thresholds | 09:19 | General candidate; thresholds local |
| Recovery measurement | Anchor, recovery move, window | Box, late-hour | General calculation; anchor/sign local |
| Local volume ratio | Candidate volume, declared baseline | Opening, 09:19, box | Prefer 30-minute feature/baseline layer |

## Event-specific and timeframe-specific features

| Feature | Owner | Why not global | Current status |
|---|---|---|---|
| FH/SH split | 09:00–09:10 scanner | Fixed 5/5 split inside a named event | Frozen |
| `CONTINUATION` | 09:00–09:10 scanner | Depends on FH/SH classification and local flat threshold | Frozen |
| `V_SHAPE` | 09:00–09:10 scanner | Named event grammar | Frozen |
| `REV_V_SHAPE` | 09:00–09:10 scanner | Named event grammar | Frozen |
| `RESISTANCE` | 09:00–09:10 scanner | Opposes FH within SH; event-specific relation | Frozen |
| `FLOW` | 09:00–09:10 scanner | Aligns with FH within SH; event-specific relation | Frozen |
| W1–W9 | 09:15–10:00 scanner | Fixed five-minute UTC partitions | Frozen |
| `A_TREND_CONTINUATION` | 09:15–10:00 scanner | Depends on early direction and full-window outcome | Frozen |
| `B_CHOP_RECOVERY_DROP` | 09:15–10:00 scanner | Named event grammar | Frozen |
| `DROP_0919` | 09:19 scanner | Fixed target minute and local drop thresholds | Frozen |
| `NARROW/WIDE` | 09:19 scanner | Local range threshold | Frozen |
| 09:19 aftermath | 09:19 scanner | Fixed post-event bars | Frozen/legacy |
| `BOX_FLAG` | Box scanner | Three-phase drop/box/recover grammar | Frozen with known defect |
| `EVENT_1/2/MIDDLE` | Phase classifier | Fixed phase windows and labels | Frozen/legacy |
| London-open surge/sell | London engine | Fixed London stages and thresholds | Legacy/multi-resolution |

## Extraction decision

### Extract now

- No new global feature should be extracted before a read-only feature comparison passes.
- Use existing `market_features_30m` and `market_regime_baselines_30m` for volume context.

### Candidate later

- `chop_test`
- `opposing_bar_selector`
- `aligned_bar_selector`
- `magnitude_bucket`
- `range_width_bucket`

Each candidate needs:

- one function contract;
- units and flat/edge policy;
- two compatible use cases;
- focused tests;
- no fixed event windows in the shared implementation.

## Non-candidates

Do not move these into `shared/`:

- 09:00–09:10 window constants;
- 09:15–10:00 W1–W9 partitions;
- 09:19 target minute;
- BOX band and three-phase labels;
- phase labels;
- London stage labels;
- any threshold used to decide a named event.

## Current action

Phase 1: compare one complete 09–10am session's raw volume calculations with `market_features_30m` and `market_regime_baselines_30m`. No scanner threshold or label changes are allowed in this phase.
